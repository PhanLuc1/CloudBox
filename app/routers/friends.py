from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import Optional, List

from app.database import get_db
from app.models import User, Friend, FriendStatus
from app.schemas.folder import (
    FriendRequest,
    FriendResponse,
    FriendListResponse,
    FriendStatusResponse,
    FriendUser
)
from app.schemas.user import MessageResponse, UserSearchResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/friends", tags=["Friends"])


@router.post("/request", response_model=FriendStatusResponse, status_code=status.HTTP_201_CREATED)
async def send_friend_request(
    friend_request: FriendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a friend request"""
    # Check if trying to add self
    if friend_request.friend_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot add yourself as a friend"
        )
    
    # Check if friend exists
    friend = db.query(User).filter(User.id == friend_request.friend_id).first()
    if not friend:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if friendship already exists (in either direction)
    existing = db.query(Friend).filter(
        or_(
            and_(
                Friend.user_id == current_user.id,
                Friend.friend_id == friend_request.friend_id
            ),
            and_(
                Friend.user_id == friend_request.friend_id,
                Friend.friend_id == current_user.id
            )
        )
    ).first()
    
    if existing:
        if existing.status == FriendStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Friend request already sent"
            )
        elif existing.status == FriendStatus.ACCEPTED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Already friends"
            )
    
    # Create friend request
    new_request = Friend(
        user_id=current_user.id,
        friend_id=friend_request.friend_id,
        status=FriendStatus.PENDING
    )
    
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    
    return FriendStatusResponse.model_validate(new_request)


@router.get("", response_model=FriendListResponse)
async def get_friends(
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get friends list"""
    # Get all friend relationships where user is involved
    query = db.query(Friend).filter(
        or_(
            Friend.user_id == current_user.id,
            Friend.friend_id == current_user.id
        )
    )
    
    # Filter by status
    if status:
        try:
            friend_status = FriendStatus(status)
            query = query.filter(Friend.status == friend_status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid status value"
            )
    
    friendships = query.all()
    
    # Build response
    friend_responses = []
    for friendship in friendships:
        # Determine which user is the friend
        if friendship.user_id == current_user.id:
            friend_user = db.query(User).filter(User.id == friendship.friend_id).first()
        else:
            friend_user = db.query(User).filter(User.id == friendship.user_id).first()
        
        if friend_user:
            friend_response = FriendResponse(
                id=friendship.id,
                user_id=friendship.user_id,
                friend_id=friendship.friend_id,
                status=friendship.status.value,
                friend=FriendUser.model_validate(friend_user),
                created_at=friendship.created_at
            )
            friend_responses.append(friend_response)
    
    return FriendListResponse(friends=friend_responses)


@router.post("/{request_id}/accept", response_model=FriendStatusResponse)
async def accept_friend_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Accept a friend request"""
    # Find the request where current user is the recipient
    friend_request = db.query(Friend).filter(
        Friend.id == request_id,
        Friend.friend_id == current_user.id,
        Friend.status == FriendStatus.PENDING
    ).first()
    
    if not friend_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Friend request not found"
        )
    
    # Update status
    friend_request.status = FriendStatus.ACCEPTED
    db.commit()
    db.refresh(friend_request)
    
    return FriendStatusResponse.model_validate(friend_request)


@router.post("/{request_id}/reject", response_model=FriendStatusResponse)
async def reject_friend_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reject a friend request"""
    # Find the request where current user is the recipient
    friend_request = db.query(Friend).filter(
        Friend.id == request_id,
        Friend.friend_id == current_user.id,
        Friend.status == FriendStatus.PENDING
    ).first()
    
    if not friend_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Friend request not found"
        )
    
    # Update status
    friend_request.status = FriendStatus.REJECTED
    db.commit()
    db.refresh(friend_request)
    
    return FriendStatusResponse.model_validate(friend_request)


@router.delete("/{friend_id}", response_model=MessageResponse)
async def remove_friend(
    friend_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a friend"""
    # Find friendship (in either direction)
    friendship = db.query(Friend).filter(
        or_(
            and_(
                Friend.user_id == current_user.id,
                Friend.friend_id == friend_id
            ),
            and_(
                Friend.user_id == friend_id,
                Friend.friend_id == current_user.id
            )
        ),
        Friend.status == FriendStatus.ACCEPTED
    ).first()
    
    if not friendship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Friendship not found"
        )
    
    db.delete(friendship)
    db.commit()
    
    return MessageResponse(message="Friend removed successfully")


@router.get("/search", response_model=List[UserSearchResponse])
async def search_users(
    q: str = Query(..., min_length=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search users by name or email"""
    # Search users (exclude current user)
    users = db.query(User).filter(
        User.id != current_user.id,
        or_(
            User.name.ilike(f"%{q}%"),
            User.email.ilike(f"%{q}%")
        )
    ).limit(20).all()
    
    # Build response with friendship status
    user_responses = []
    for user in users:
        # Check friendship status
        friendship = db.query(Friend).filter(
            or_(
                and_(
                    Friend.user_id == current_user.id,
                    Friend.friend_id == user.id
                ),
                and_(
                    Friend.user_id == user.id,
                    Friend.friend_id == current_user.id
                )
            )
        ).first()
        
        is_friend = False
        friend_request_status = "none"
        
        if friendship:
            if friendship.status == FriendStatus.ACCEPTED:
                is_friend = True
                friend_request_status = "accepted"
            elif friendship.status == FriendStatus.PENDING:
                friend_request_status = "pending"
        
        user_response = UserSearchResponse(
            id=user.id,
            name=user.name,
            email=user.email,
            avatar=user.avatar,
            is_friend=is_friend,
            friend_request_status=friend_request_status
        )
        user_responses.append(user_response)
    
    return user_responses
