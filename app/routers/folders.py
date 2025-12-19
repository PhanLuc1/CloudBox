from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.database import get_db
from app.models import User, Folder, File as FileModel
from app.schemas.folder import FolderCreate, FolderResponse, FolderListResponse
from app.schemas.user import MessageResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/folders", tags=["Folders"])


@router.post("", response_model=FolderResponse, status_code=status.HTTP_201_CREATED)
async def create_folder(
    folder_data: FolderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new folder"""
    # Verify parent folder if provided
    if folder_data.parent_id:
        parent = db.query(Folder).filter(
            Folder.id == folder_data.parent_id,
            Folder.owner_id == current_user.id
        ).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent folder not found"
            )
    
    # Check for duplicate folder name in same location
    existing = db.query(Folder).filter(
        Folder.name == folder_data.name,
        Folder.parent_id == folder_data.parent_id,
        Folder.owner_id == current_user.id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Folder with this name already exists in this location"
        )
    
    # Create folder
    new_folder = Folder(
        name=folder_data.name,
        parent_id=folder_data.parent_id,
        owner_id=current_user.id
    )
    
    db.add(new_folder)
    db.commit()
    db.refresh(new_folder)
    
    # Get file count
    file_count = db.query(func.count(FileModel.id)).filter(
        FileModel.folder_id == new_folder.id
    ).scalar()
    
    response = FolderResponse.model_validate(new_folder)
    response.file_count = file_count
    return response


@router.get("", response_model=FolderListResponse)
async def get_folders(
    parent_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's folders"""
    query = db.query(Folder).filter(Folder.owner_id == current_user.id)
    
    # Filter by parent
    if parent_id:
        query = query.filter(Folder.parent_id == parent_id)
    else:
        # Get root folders (no parent)
        query = query.filter(Folder.parent_id.is_(None))
    
    folders = query.order_by(Folder.name).all()
    
    # Build response with file counts
    folder_responses = []
    for folder in folders:
        file_count = db.query(func.count(FileModel.id)).filter(
            FileModel.folder_id == folder.id
        ).scalar()
        
        folder_response = FolderResponse.model_validate(folder)
        folder_response.file_count = file_count
        folder_responses.append(folder_response)
    
    return FolderListResponse(folders=folder_responses)


@router.delete("/{folder_id}", response_model=MessageResponse)
async def delete_folder(
    folder_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a folder (and all its contents)"""
    folder = db.query(Folder).filter(
        Folder.id == folder_id,
        Folder.owner_id == current_user.id
    ).first()
    
    if not folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder not found"
        )
    
    # Delete folder (cascade will handle subfolders and files)
    db.delete(folder)
    db.commit()
    
    return MessageResponse(message="Folder deleted successfully")
