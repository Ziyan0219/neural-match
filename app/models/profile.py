from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel

Base = declarative_base()


class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    linkedin_url = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    current_company = Column(String)
    position = Column(String)
    location = Column(String)
    education = Column(JSON)  # List of education entries
    research_interests = Column(JSON)  # Extracted from papers/posts
    mutual_connections = Column(Integer, default=0)
    relevance_score = Column(Float, default=0.0)
    papers = Column(JSON)  # Google Scholar data
    profile_summary = Column(Text)
    contact_info = Column(JSON)  # Email, phone if available
    
    # Connection status
    connection_status = Column(String, default="not_connected")  # not_connected, pending, connected
    connection_sent_at = Column(DateTime)
    connection_accepted_at = Column(DateTime)
    last_interaction_at = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    conversations = relationship("Conversation", back_populates="profile")
    interactions = relationship("Interaction", back_populates="profile")


class ProfileCreate(BaseModel):
    linkedin_url: str
    name: str
    current_company: Optional[str] = None
    position: Optional[str] = None
    location: Optional[str] = None
    education: Optional[List[Dict[str, Any]]] = []
    research_interests: Optional[List[str]] = []
    profile_summary: Optional[str] = None


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    current_company: Optional[str] = None
    position: Optional[str] = None
    location: Optional[str] = None
    education: Optional[List[Dict[str, Any]]] = None
    research_interests: Optional[List[str]] = None
    relevance_score: Optional[float] = None
    papers: Optional[List[Dict[str, Any]]] = None
    profile_summary: Optional[str] = None
    connection_status: Optional[str] = None


class ProfileResponse(BaseModel):
    id: int
    linkedin_url: str
    name: str
    current_company: Optional[str]
    position: Optional[str]
    location: Optional[str]
    education: Optional[List[Dict[str, Any]]]
    research_interests: Optional[List[str]]
    mutual_connections: int
    relevance_score: float
    papers: Optional[List[Dict[str, Any]]]
    profile_summary: Optional[str]
    connection_status: str
    connection_sent_at: Optional[datetime]
    connection_accepted_at: Optional[datetime]
    last_interaction_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True