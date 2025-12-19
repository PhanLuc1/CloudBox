from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import os
import uuid

from app.database import get_db
from app.models import User, File as FileModel, Like, Favorite, FileShare, Folder
from app.schemas.file import FileResponse as FileSchema, FileDetailResponse, FileListResponse, FileOwner, SharedUser
from app.schemas.user import MessageResponse
from app.dependencies import get_current_user
from app.services.thumbnail import thumbnail_service
from app.utils.helpers import get_file_type, get_mime_type, mb_to_bytes
from app.configs.config import UPLOAD_DIR, MAX_FILE_SIZE_MB

router = APIRouter(prefix="/files", tags=["Files"])


def save_file_local(content: bytes, filename: str) -> str:
    ext = os.path.splitext(filename)[1]
    name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / name
    with open(path, "wb") as f:
        f.write(content)
    return f"/uploads/{name}"


def save_thumbnail_local(content: bytes, filename: str) -> str:
    ext = os.path.splitext(filename)[1]
    name = f"thumb_{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / name
    with open(path, "wb") as f:
        f.write(content)
    return f"/uploads/{name}"


def delete_local_file(file_url: Optional[str]):
    if not file_url:
        return
    filename = file_url.replace("/uploads/", "")
    path = UPLOAD_DIR / filename
    if path.exists():
        path.unlink()


def file_to_dict(f, likes, is_liked=False, is_favorite=False):
    return {
        "id": f.id,
        "name": f.name,
        "type": f.type,
        "mime_type": f.mime_type,
        "size": f.size,
        "url": f.url,
        "thumbnail_url": f.thumbnail_url,
        "is_public": f.is_public,
        "folder_id": f.folder_id,
        "owner_id": f.owner_id,
        "created_at": f.created_at,
        "updated_at": f.updated_at,
        "likes": likes,
        "is_liked": is_liked,
        "is_favorite": is_favorite,
    }


@router.post("/upload", response_model=FileSchema, status_code=status.HTTP_201_CREATED)
async def upload_file(file: UploadFile = File(...), folder_id: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    content = await file.read()
    size = len(content)

    if size > mb_to_bytes(MAX_FILE_SIZE_MB):
        raise HTTPException(status_code=413, detail="File too large")

    used = current_user.storage_used or 0
    limit = current_user.storage_limit or 0
    if used + size > limit:
        raise HTTPException(status_code=413, detail="Storage limit exceeded")

    if folder_id:
        folder = db.query(Folder).filter(Folder.id == folder_id, Folder.owner_id == current_user.id).first()
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")

    mime_type = file.content_type or get_mime_type(file.filename)
    file_type = get_file_type(mime_type)

    file_url = save_file_local(content, file.filename)

    thumbnail_url = None
    if file_type == "image":
        thumb = await thumbnail_service.create_thumbnail(content, mime_type)
        if thumb:
            thumbnail_url = save_thumbnail_local(thumb, file.filename)

    new_file = FileModel(
        name=file.filename,
        type=file_type,
        mime_type=mime_type,
        size=size,
        url=file_url,
        thumbnail_url=thumbnail_url,
        owner_id=current_user.id,
        folder_id=folder_id,
    )

    current_user.storage_used = used + size
    db.add(new_file)
    db.commit()
    db.refresh(new_file)

    return FileSchema.model_validate(file_to_dict(new_file, likes=0))


@router.get("", response_model=FileListResponse)
async def get_files(folder_id: Optional[str] = Query(None), type: Optional[str] = Query(None), search: Optional[str] = Query(None), page: int = Query(1, ge=1), limit: int = Query(50, ge=1, le=100), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(FileModel).filter(FileModel.owner_id == current_user.id)

    if folder_id:
        query = query.filter(FileModel.folder_id == folder_id)
    if type:
        query = query.filter(FileModel.type == type)
    if search:
        query = query.filter(FileModel.name.ilike(f"%{search}%"))

    total = query.count()
    files = query.order_by(FileModel.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    results = []
    for f in files:
        likes = db.query(func.count(Like.id)).filter(Like.file_id == f.id).scalar()
        is_liked = db.query(Like).filter(Like.file_id == f.id, Like.user_id == current_user.id).first() is not None
        is_favorite = db.query(Favorite).filter(Favorite.file_id == f.id, Favorite.user_id == current_user.id).first() is not None
        results.append(FileSchema.model_validate(file_to_dict(f, likes, is_liked, is_favorite)))

    return FileListResponse(files=results, pagination={"page": page, "limit": limit, "total": total, "total_pages": (total + limit - 1) // limit})


@router.get("/favorites", response_model=FileListResponse)
async def get_favorite_files(page: int = Query(1), limit: int = Query(50), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(FileModel).join(Favorite, Favorite.file_id == FileModel.id).filter(Favorite.user_id == current_user.id)
    total = query.count()
    files = query.order_by(FileModel.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    results = []
    for f in files:
        likes = db.query(func.count(Like.id)).filter(Like.file_id == f.id).scalar()
        is_liked = db.query(Like).filter(Like.file_id == f.id, Like.user_id == current_user.id).first() is not None
        results.append(FileSchema.model_validate(file_to_dict(f, likes, is_liked, True)))

    return FileListResponse(files=results, pagination={"page": page, "limit": limit, "total": total, "total_pages": (total + limit - 1) // limit})


@router.get("/shared", response_model=FileListResponse)
async def get_shared_files(page: int = Query(1), limit: int = Query(50), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(FileModel).join(FileShare, FileShare.file_id == FileModel.id).filter(FileShare.user_id == current_user.id)
    total = query.count()
    files = query.order_by(FileModel.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    results = []
    for f in files:
        likes = db.query(func.count(Like.id)).filter(Like.file_id == f.id).scalar()
        is_liked = db.query(Like).filter(Like.file_id == f.id, Like.user_id == current_user.id).first() is not None
        is_favorite = db.query(Favorite).filter(Favorite.file_id == f.id, Favorite.user_id == current_user.id).first() is not None
        results.append(FileSchema.model_validate(file_to_dict(f, likes, is_liked, is_favorite)))

    return FileListResponse(files=results, pagination={"page": page, "limit": limit, "total": total, "total_pages": (total + limit - 1) // limit})


@router.post("/{file_id}/share", response_model=MessageResponse)
async def share_file(file_id: str, payload: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_ids = payload.get("userIds", [])
    file = db.query(FileModel).filter(FileModel.id == file_id, FileModel.owner_id == current_user.id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found or forbidden")

    for user_id in user_ids:
        if not db.query(FileShare).filter(FileShare.file_id == file_id, FileShare.user_id == user_id).first():
            db.add(FileShare(file_id=file_id, user_id=user_id))

    db.commit()
    return MessageResponse(message="File shared successfully")


@router.delete("/{file_id}/share/{user_id}", response_model=MessageResponse)
async def revoke_share(file_id: str, user_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    share = db.query(FileShare).join(FileModel).filter(FileShare.file_id == file_id, FileModel.owner_id == current_user.id, FileShare.user_id == user_id).first()
    if not share:
        raise HTTPException(status_code=404, detail="Share not found")
    db.delete(share)
    db.commit()
    return MessageResponse(message="Share revoked successfully")


@router.post("/{file_id}/favorite", response_model=MessageResponse)
async def add_favorite(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.query(Favorite).filter(Favorite.file_id == file_id, Favorite.user_id == current_user.id).first():
        db.add(Favorite(file_id=file_id, user_id=current_user.id))
        db.commit()
    return MessageResponse(message="Added to favorites")


@router.delete("/{file_id}/favorite", response_model=MessageResponse)
async def remove_favorite(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fav = db.query(Favorite).filter(Favorite.file_id == file_id, Favorite.user_id == current_user.id).first()
    if fav:
        db.delete(fav)
        db.commit()
    return MessageResponse(message="Removed from favorites")


@router.post("/{file_id}/like")
async def like_file(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.query(Like).filter(Like.file_id == file_id, Like.user_id == current_user.id).first():
        db.add(Like(file_id=file_id, user_id=current_user.id))
        db.commit()
    likes = db.query(func.count(Like.id)).filter(Like.file_id == file_id).scalar()
    return {"fileId": file_id, "likes": likes, "isLiked": True}


@router.delete("/{file_id}/like")
async def unlike_file(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    like = db.query(Like).filter(Like.file_id == file_id, Like.user_id == current_user.id).first()
    if like:
        db.delete(like)
        db.commit()
    likes = db.query(func.count(Like.id)).filter(Like.file_id == file_id).scalar()
    return {"fileId": file_id, "likes": likes, "isLiked": False}


@router.get("/{file_id}/download")
async def download_file(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="File not found")

    filename = f.url.replace("/uploads/", "")
    path = UPLOAD_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing")

    return FileResponse(path=str(path), media_type=f.mime_type, filename=f.name)


@router.delete("/{file_id}", response_model=MessageResponse)
async def delete_file(file_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(FileModel).filter(FileModel.id == file_id, FileModel.owner_id == current_user.id).first()
    if not f:
        raise HTTPException(status_code=404, detail="File not found")

    delete_local_file(f.url)
    delete_local_file(f.thumbnail_url)
    current_user.storage_used = (current_user.storage_used or 0) - f.size
    db.delete(f)
    db.commit()

    return MessageResponse(message="File deleted successfully")
