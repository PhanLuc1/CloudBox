from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Folder Schemas
class FolderCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    parent_id: Optional[str] = None


class FolderResponse(BaseModel):
    id: str
    name: str
    parent_id: Optional[str]
    owner_id: str
    file_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class FolderListResponse(BaseModel):
    folders: List[FolderResponse]


# Friend Schemas
class FriendRequest(BaseModel):
    friend_id: str


class FriendUser(BaseModel):
    id: str
    name: str
    email: str
    avatar: str

    class Config:
        from_attributes = True


class FriendResponse(BaseModel):
    id: str
    user_id: str
    friend_id: str
    status: str
    friend: FriendUser
    created_at: datetime

    class Config:
        from_attributes = True


class FriendListResponse(BaseModel):
    friends: List[FriendResponse]


class FriendStatusResponse(BaseModel):
    id: str
    user_id: str
    friend_id: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Storage Schemas
class StorageStats(BaseModel):
    storage_used: int
    storage_limit: int
    storage_percent: float
    file_count: int
    files_by_type: dict
