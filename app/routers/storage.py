from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, File as FileModel
from app.schemas.folder import StorageStats
from app.dependencies import get_current_user

router = APIRouter(prefix="/storage", tags=["Storage"])


@router.get("/stats", response_model=StorageStats)
async def get_storage_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get storage statistics for current user"""
    # Get total file count
    file_count = db.query(func.count(FileModel.id)).filter(
        FileModel.owner_id == current_user.id
    ).scalar()
    
    # Get files by type
    files_by_type = {}
    for file_type in ["image", "video", "document", "audio", "other"]:
        count = db.query(func.count(FileModel.id)).filter(
            FileModel.owner_id == current_user.id,
            FileModel.type == file_type
        ).scalar()
        files_by_type[file_type] = count
    
    # Calculate storage percentage
    storage_percent = (current_user.storage_used / current_user.storage_limit * 100) if current_user.storage_limit > 0 else 0
    
    return StorageStats(
        storage_used=current_user.storage_used,
        storage_limit=current_user.storage_limit,
        storage_percent=round(storage_percent, 2),
        file_count=file_count,
        files_by_type=files_by_type
    )
