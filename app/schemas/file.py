from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class FileUpdate(BaseModel):
    name: Optional[str] = None
    is_public: Optional[bool] = None
    folder_id: Optional[str] = None


class FileOwner(BaseModel):
    id: str
    name: str
    email: str
    avatar: str

    class Config:
        from_attributes = True


class SharedUser(BaseModel):
    user_id: str
    user_name: str
    user_avatar: str
    shared_at: datetime

    class Config:
        from_attributes = True


class FileResponse(BaseModel):
    id: str
    name: str
    type: str
    mime_type: str
    size: int
    url: str
    thumbnail_url: Optional[str]
    owner_id: str
    folder_id: Optional[str]
    is_public: bool
    likes: int = 0
    is_liked: bool = False
    is_favorite: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FileDetailResponse(FileResponse):
    owner: FileOwner
    shared_with: List[SharedUser] = []

    class Config:
        from_attributes = True


class FileListResponse(BaseModel):
    files: List[FileResponse]
    pagination: dict


class FileShareRequest(BaseModel):
    user_ids: List[str] = Field(..., min_items=1)


class FileShareResponse(BaseModel):
    message: str
    shared_with: List[SharedUser]


class LikeResponse(BaseModel):
    file_id: str
    likes: int
    is_liked: bool


class FavoriteResponse(BaseModel):
    file_id: str
    is_favorite: bool
