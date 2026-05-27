from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class MessageBase(BaseModel):
    role: str
    content: str


class MessageCreate(MessageBase):
    metadata_: Optional[dict] = Field(None, alias="metadata")
    model_config = ConfigDict(populate_by_name=True)


class MessageResponse(MessageBase):
    id: str
    chat_id: str
    model: Optional[str] = None
    tokens: Optional[int] = None
    finish_reason: Optional[str] = None
    metadata_: Optional[dict] = Field(None, alias="metadata")
    created_at: datetime
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ChatCreate(BaseModel):
    title: str = "New Chat"
    model: str = "llama3"
    system_prompt: str = "You are a helpful, harmless, and honest AI assistant."
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=32000)


class ChatUpdate(BaseModel):
    title: Optional[str] = None
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=32000)
    is_pinned: Optional[bool] = None
    is_archived: Optional[bool] = None


class ChatResponse(BaseModel):
    id: str
    title: str
    model: str
    system_prompt: str
    temperature: float
    max_tokens: int
    is_pinned: bool
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    model_config = ConfigDict(from_attributes=True)


class ChatDetailResponse(ChatResponse):
    messages: List[MessageResponse] = []
    model_config = ConfigDict(from_attributes=True)


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1)
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=32000)
    stream: bool = True


class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str
    size: Optional[str] = None
    context_length: Optional[int] = None
    is_available: bool = True


class ModelsResponse(BaseModel):
    models: List[ModelInfo]
    default_model: str


class HealthResponse(BaseModel):
    status: str
    version: str
    ollama_connected: bool
    database_connected: bool
    active_model: str

class PersonaMode(BaseModel):
    id: str
    name: str
    description: str
    system_prompt: str
    temperature: float
    icon: str


class PromptTemplate(BaseModel):
    id: str
    title: str
    description: str
    prompt: str
    category: str


class PersonasResponse(BaseModel):
    personas: List[PersonaMode]


class TemplatesResponse(BaseModel):
    templates: List[PromptTemplate]


class ReasoningRequest(BaseModel):
    content: str
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=32000)
    stream: bool = True