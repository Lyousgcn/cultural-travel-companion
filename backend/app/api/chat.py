from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.models import User, ChatSession, ChatMessage
from app.schemas.schemas import ChatSessionCreate, ChatSessionResponse, MessageCreate
from app.api.auth import get_current_user
from app.services.milvus_service import MilvusService
from app.services.llm_service import LLMService

router = APIRouter()
milvus_service = MilvusService()
llm_service = LLMService()

@router.post("/sessions", response_model=ChatSessionResponse)
def create_session(session_in: ChatSessionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_session = ChatSession(title=session_in.title, user_id=current_user.id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

@router.get("/sessions", response_model=List[ChatSessionResponse])
def list_sessions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ChatSession).filter(ChatSession.user_id == current_user.id).order_by(ChatSession.created_at.desc()).all()

@router.delete("/sessions/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"detail": "Session deleted"}

@router.post("/sessions/{session_id}/chat")
async def chat(
    session_id: int,
    msg_in: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # 1. Search Milvus for context
    results = milvus_service.search(msg_in.kb_ids, msg_in.content)
    context = "\n".join([r["text"] for r in results])

    # 2. Get history
    history_msgs = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.desc()).limit(msg_in.history_len).all()
    history = [{"role": m.role, "content": m.content} for m in reversed(history_msgs)]

    # 3. Stream from LLM
    def generate():
        full_response = ""
        for chunk in llm_service.generate_response(
            query=msg_in.content,
            context=context,
            history=history,
            model=msg_in.model,
            temperature=msg_in.temperature,
            top_p=msg_in.top_p,
            max_tokens=msg_in.max_tokens
        ):
            full_response += chunk
            yield chunk

        # Save messages after generation
        user_msg = ChatMessage(session_id=session_id, role="user", content=msg_in.content)
        assistant_msg = ChatMessage(session_id=session_id, role="assistant", content=full_response)
        db.add(user_msg)
        db.add(assistant_msg)
        db.commit()

    return StreamingResponse(generate(), media_type="text/event-stream")

@router.get("/sessions/{session_id}/messages")
def list_messages(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc()).all()
