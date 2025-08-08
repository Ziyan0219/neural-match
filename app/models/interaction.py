from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from enum import Enum

Base = declarative_base()


class InteractionType(str, Enum):
    CONNECTION_SENT = "connection_sent"
    CONNECTION_ACCEPTED = "connection_accepted"
    MESSAGE_SENT = "message_sent"
    MESSAGE_RECEIVED = "message_received"
    PROFILE_VIEWED = "profile_viewed"
    POST_LIKED = "post_liked"
    POST_COMMENTED = "post_commented"
    PAPER_SHARED = "paper_shared"
    MEETING_SCHEDULED = "meeting_scheduled"
    MEETING_COMPLETED = "meeting_completed"
    EMAIL_SENT = "email_sent"
    EMAIL_RECEIVED = "email_received"
    HOLIDAY_GREETING = "holiday_greeting"
    CONGRATULATIONS = "congratulations"


class InteractionOutcome(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    NO_RESPONSE = "no_response"
    PENDING = "pending"


class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    interaction_type = Column(SQLEnum(InteractionType), nullable=False)
    
    # Interaction details
    subject = Column(String)
    content = Column(Text)
    platform = Column(String, default="linkedin")  # linkedin, email, phone, etc.
    
    # Outcome tracking
    outcome = Column(SQLEnum(InteractionOutcome), default=InteractionOutcome.PENDING)
    response_received = Column(String, default=False)
    response_time_hours = Column(Integer)  # How long they took to respond
    response_content = Column(Text)
    
    # Automation metadata
    was_automated = Column(String, default=False)
    automation_confidence = Column(Integer)  # AI confidence in the interaction
    follow_up_needed = Column(String, default=False)
    follow_up_scheduled_at = Column(DateTime)
    
    # Context and analysis
    context_tags = Column(JSON)  # Tags for categorizing interactions
    ai_analysis = Column(Text)  # AI analysis of the interaction success
    next_suggested_action = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    occurred_at = Column(DateTime, default=datetime.utcnow)
    response_received_at = Column(DateTime)
    
    # Relationships
    profile = relationship("Profile", back_populates="interactions")


class InteractionCreate(BaseModel):
    profile_id: int
    interaction_type: InteractionType
    subject: Optional[str] = None
    content: Optional[str] = None
    platform: str = "linkedin"
    was_automated: bool = False
    automation_confidence: Optional[int] = None
    context_tags: Optional[list] = []
    occurred_at: Optional[datetime] = None


class InteractionUpdate(BaseModel):
    subject: Optional[str] = None
    content: Optional[str] = None
    outcome: Optional[InteractionOutcome] = None
    response_received: Optional[bool] = None
    response_time_hours: Optional[int] = None
    response_content: Optional[str] = None
    follow_up_needed: Optional[bool] = None
    follow_up_scheduled_at: Optional[datetime] = None
    context_tags: Optional[list] = None
    ai_analysis: Optional[str] = None
    next_suggested_action: Optional[str] = None
    response_received_at: Optional[datetime] = None


class InteractionResponse(BaseModel):
    id: int
    profile_id: int
    interaction_type: InteractionType
    subject: Optional[str]
    content: Optional[str]
    platform: str
    outcome: InteractionOutcome
    response_received: bool
    response_time_hours: Optional[int]
    response_content: Optional[str]
    was_automated: bool
    automation_confidence: Optional[int]
    follow_up_needed: bool
    follow_up_scheduled_at: Optional[datetime]
    context_tags: Optional[list]
    ai_analysis: Optional[str]
    next_suggested_action: Optional[str]
    created_at: datetime
    occurred_at: datetime
    response_received_at: Optional[datetime]

    class Config:
        from_attributes = True