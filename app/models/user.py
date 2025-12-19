from sqlalchemy import Column, String, BigInteger, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import uuid


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)
    avatar = Column(String, default="https://ui-avatars.com/api/?name=User")
    storage_used = Column(BigInteger, default=0)  # in bytes
    storage_limit = Column(BigInteger, default=10737418240)  # 10GB in bytes
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    files = relationship("File", back_populates="owner", cascade="all, delete-orphan")
    folders = relationship("Folder", back_populates="owner", cascade="all, delete-orphan")
    sent_friend_requests = relationship(
        "Friend", 
        foreign_keys="Friend.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    received_friend_requests = relationship(
        "Friend",
        foreign_keys="Friend.friend_id",
        back_populates="friend",
        cascade="all, delete-orphan"
    )
    likes = relationship("Like", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    shared_files = relationship("FileShare", back_populates="user", cascade="all, delete-orphan")
