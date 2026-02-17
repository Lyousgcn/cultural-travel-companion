from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str
    captcha: str

class UserLogin(UserBase):
    password: str
    captcha: str

class Token(BaseModel):
    access_token: str
    token_type: str

class KBBase(BaseModel):
    name: str
    description: Optional[str] = None

class KBCreate(KBBase):
    pass

class KBResponse(KBBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class DocumentResponse(BaseModel):
    id: int
    filename: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class ChatSessionCreate(BaseModel):
    title: Optional[str] = "新对话"

class ChatSessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    kb_ids: List[int]
    content: str
    model: str = "qwen-max"
    temperature: float = 0.7
    top_p: float = 0.8
    max_tokens: int = 1500
    history_len: int = 5
