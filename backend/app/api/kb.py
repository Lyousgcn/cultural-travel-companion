import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.models import User, KnowledgeBase, Document
from app.schemas.schemas import KBCreate, KBResponse, DocumentResponse
from app.api.auth import get_current_user
from app.services.parser import DocumentParser
from app.services.milvus_service import MilvusService

router = APIRouter()
milvus_service = MilvusService()

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/", response_model=KBResponse)
def create_kb(kb_in: KBCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_kb = KnowledgeBase(name=kb_in.name, description=kb_in.description, user_id=current_user.id)
    db.add(db_kb)
    db.commit()
    db.refresh(db_kb)
    return db_kb

@router.get("/", response_model=List[KBResponse])
def list_kbs(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(KnowledgeBase).filter(KnowledgeBase.user_id == current_user.id).all()

@router.post("/{kb_id}/upload")
async def upload_document(
    kb_id: int, 
    file: UploadFile = File(...),
    chunk_size: int = Form(500),
    chunk_overlap: int = Form(50),
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id, KnowledgeBase.user_id == current_user.id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    db_doc = Document(
        filename=file.filename,
        file_path=file_path,
        file_type=os.path.splitext(file.filename)[1],
        kb_id=kb_id,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        status="processing"
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    try:
        # Parsing and indexing
        text = DocumentParser.parse_file(file_path)
        chunks = DocumentParser.split_text(text, chunk_size, chunk_overlap)
        milvus_service.insert_chunks(kb_id, db_doc.id, chunks)
        
        db_doc.status = "completed"
    except Exception as e:
        db_doc.status = "failed"
        print(f"Failed to process document: {e}")
    
    db.commit()
    return {"id": db_doc.id, "filename": db_doc.filename, "status": db_doc.status}

@router.get("/{kb_id}/documents", response_model=List[DocumentResponse])
def list_documents(kb_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Document).filter(Document.kb_id == kb_id).all()

@router.delete("/documents/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete from Milvus
    milvus_service.delete_by_doc_id(doc_id)
    
    # Delete from local storage
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)
        
    db.delete(doc)
    db.commit()
    return {"detail": "Document deleted"}
