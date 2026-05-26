import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.db.database import get_db
from app.models.chat import Chat
from app.models.message import Message
from app.schemas.chat import (
    ChatCreate, ChatUpdate, ChatResponse,
    ChatDetailResponse, MessageResponse, SendMessageRequest
)
from app.services import chat_service
from app.core.config import settings

router = APIRouter()


async def chat_to_response(chat: Chat, db: AsyncSession) -> ChatResponse:
    count = await chat_service.get_message_count(chat.id, db)
    data = {c.name: getattr(chat, c.name) for c in chat.__table__.columns}
    data["message_count"] = count
    return ChatResponse(**data)


@router.get("", response_model=List[ChatResponse])
async def list_chats(include_archived: bool = False, db: AsyncSession = Depends(get_db)):
    query = select(Chat)
    if not include_archived:
        query = query.where(Chat.is_archived == False)
    query = query.order_by(desc(Chat.is_pinned), desc(Chat.updated_at))
    result = await db.execute(query)
    chats = result.scalars().all()
    return [await chat_to_response(c, db) for c in chats]


@router.get("/{chat_id}", response_model=ChatDetailResponse)
async def get_chat(chat_id: str, db: AsyncSession = Depends(get_db)):
    chat = await chat_service.get_chat_or_404(chat_id, db)
    count = await chat_service.get_message_count(chat_id, db)
    data = {c.name: getattr(chat, c.name) for c in chat.__table__.columns}
    data["message_count"] = count
    data["messages"] = chat.messages
    return ChatDetailResponse(**data)


@router.post("", response_model=ChatResponse, status_code=201)
async def create_chat(payload: ChatCreate, db: AsyncSession = Depends(get_db)):
    chat = await chat_service.create_chat(payload, db)
    return await chat_to_response(chat, db)


@router.patch("/{chat_id}", response_model=ChatResponse)
async def update_chat(chat_id: str, payload: ChatUpdate, db: AsyncSession = Depends(get_db)):
    chat = await chat_service.get_chat_or_404(chat_id, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(chat, field, value)
    await db.flush()
    return await chat_to_response(chat, db)


@router.delete("/{chat_id}", status_code=204)
async def delete_chat(chat_id: str, db: AsyncSession = Depends(get_db)):
    chat = await chat_service.get_chat_or_404(chat_id, db)
    await db.delete(chat)


@router.get("/{chat_id}/messages", response_model=List[MessageResponse])
async def get_messages(chat_id: str, db: AsyncSession = Depends(get_db)):
    await chat_service.get_chat_or_404(chat_id, db)
    result = await db.execute(
        select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at)
    )
    return result.scalars().all()


@router.post("/{chat_id}/messages")
async def send_message(
    chat_id: str,
    payload: SendMessageRequest,
    db: AsyncSession = Depends(get_db),
):
    if payload.stream:
        async def event_generator():
            try:
                async for token in chat_service.stream_message(chat_id, payload, db):
                    yield f"data: {json.dumps({'token': token})}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )
    else:
        user_msg, ai_msg = await chat_service.send_message(chat_id, payload, db)
        return {
            "user_message": user_msg,
            "assistant_message": ai_msg,
        }


@router.delete("/{chat_id}/messages", status_code=204)
async def clear_messages(chat_id: str, db: AsyncSession = Depends(get_db)):
    await chat_service.get_chat_or_404(chat_id, db)
    result = await db.execute(select(Message).where(Message.chat_id == chat_id))
    for msg in result.scalars().all():
        await db.delete(msg)