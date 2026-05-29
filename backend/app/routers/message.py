# ============================================================
# CubicCQUPT Backend — 公开留言提交路由
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.message import MessageCreate, MessageOut
from app.services.message_service import create_message

router = APIRouter()


@router.post("/submit", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
async def submit_message(
    data: MessageCreate,
    db: Session = Depends(get_db),
):
    """公开接口：提交留言"""
    message = create_message(db, data)
    return MessageOut.model_validate(message)
