from typing import List, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from fastapi import HTTPException, status
from loguru import logger

from app.models.chat import Chat
from app.models.message import Message
from app.schemas.chat import ChatCreate, ChatUpdate, SendMessageRequest
from app.services.ollama_service import ollama_service
from app.core.config import settings


async def get_chat_or_404(chat_id: str, db: AsyncSession) -> Chat:
    result = await db.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail=f"Chat '{chat_id}' not found")
    return chat


async def get_message_count(chat_id: str, db: AsyncSession) -> int:
    result = await db.execute(
        select(func.count()).where(Message.chat_id == chat_id)
    )
    return result.scalar() or 0


def build_chat_history(messages: List[Message]) -> List[dict]:
    history = []
    for msg in messages[-settings.MAX_HISTORY_MESSAGES:]:
        if msg.role in ("user", "assistant"):
            history.append({"role": msg.role, "content": msg.content})
    return history


async def create_chat(payload: ChatCreate, db: AsyncSession) -> Chat:
    chat = Chat(
        title=payload.title,
        model=payload.model or settings.OLLAMA_DEFAULT_MODEL,
        system_prompt=payload.system_prompt or settings.DEFAULT_SYSTEM_PROMPT,
        temperature=payload.temperature,
        max_tokens=payload.max_tokens,
    )
    db.add(chat)
    await db.flush()
    return chat


async def send_message(
    chat_id: str,
    payload: SendMessageRequest,
    db: AsyncSession,
) -> tuple[Message, Message]:
    chat = await get_chat_or_404(chat_id, db)

    # Save user message
    user_msg = Message(
        chat_id=chat_id,
        role="user",
        content=payload.content,
    )
    db.add(user_msg)
    await db.flush()

    # Build history for context
    result = await db.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.created_at)
    )
    all_messages = result.scalars().all()
    history = build_chat_history(all_messages)

    # Call Ollama
    model = payload.model or chat.model
    temperature = payload.temperature or chat.temperature
    max_tokens = payload.max_tokens or chat.max_tokens

    try:
        ai_content = await ollama_service.chat(
            model=model,
            messages=history,
            system_prompt=chat.system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        raise HTTPException(status_code=503, detail=f"AI error: {str(e)}")

    # Save assistant message
    ai_msg = Message(
        chat_id=chat_id,
        role="assistant",
        content=ai_content,
        model=model,
    )
    db.add(ai_msg)

    # Auto-title chat on first message
    count = await get_message_count(chat_id, db)
    if count <= 2 and chat.title == "New Chat":
        chat.title = payload.content[:50] + ("..." if len(payload.content) > 50 else "")

    await db.flush()
    return user_msg, ai_msg


async def stream_message(
    chat_id: str,
    payload: SendMessageRequest,
    db: AsyncSession,
) -> AsyncGenerator[str, None]:
    chat = await get_chat_or_404(chat_id, db)

    # Save user message immediately
    user_msg = Message(
        chat_id=chat_id,
        role="user",
        content=payload.content,
    )
    db.add(user_msg)
    await db.flush()
    await db.commit()

    # Build history
    result = await db.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.created_at)
    )
    all_messages = result.scalars().all()
    history = build_chat_history(all_messages)

    model = payload.model or chat.model
    temperature = payload.temperature or chat.temperature
    max_tokens = payload.max_tokens or chat.max_tokens

    full_content = ""

    async for token in ollama_service.chat_stream(
        model=model,
        messages=history,
        system_prompt=chat.system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    ):
        full_content += token
        yield token

    # Save completed assistant message
    ai_msg = Message(
        chat_id=chat_id,
        role="assistant",
        content=full_content,
        model=model,
    )
    db.add(ai_msg)

    if chat.title == "New Chat" and payload.content:
        chat.title = payload.content[:50] + ("..." if len(payload.content) > 50 else "")

    await db.commit()



REASONING_PREFIX = """Before answering, think through this step by step:

1. UNDERSTAND the question
2. ANALYZE the key components  
3. REASON through it carefully
4. VERIFY your thinking
5. Then provide your final answer

Question: """


async def send_message_with_reasoning(
    chat_id: str,
    payload: SendMessageRequest,
    db: AsyncSession,
    reasoning_mode: bool = False,
) -> AsyncGenerator[str, None]:
    """Stream a message, optionally with reasoning mode prefix."""
    if reasoning_mode:
        modified_content = REASONING_PREFIX + payload.content
        modified_payload = SendMessageRequest(
            content=modified_content,
            model=payload.model,
            temperature=min((payload.temperature or 0.7), 0.5),
            max_tokens=payload.max_tokens or 4096,
            stream=True,
        )
    else:
        modified_payload = payload

    async for token in stream_message(chat_id, modified_payload, db):
        yield token