from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from enum import Enum

Base = declarative_base()


class ConversationStatus(str, Enum):
    INITIATED = "initiated"
    ONGOING = "ongoing"
    SCHEDULED_CALL = "scheduled_call"
    COMPLETED_CALL = "completed_call"
    MAINTAINING = "maintaining"
    ARCHIVED = "archived"


class MessageType(str, Enum):
    CONNECTION_REQUEST = "connection_request"
    INITIAL_MESSAGE = "initial_message"
    FOLLOW_UP = "follow_up"
    MEETING_REQUEST = "meeting_request"
    THANK_YOU = "thank_you"
    MAINTENANCE = "maintenance"


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    status = Column(SQLEnum(ConversationStatus), default=ConversationStatus.INITIATED)
    
    # Conversation metadata
    subject = Column(String)
    context = Column(Text)  # Background information for this conversation
    next_action = Column(Text)  # AI-suggested next step
    next_action_due = Column(DateTime)  # When to take the next action
    
    # Meeting scheduling
    meeting_scheduled_at = Column(DateTime)
    meeting_completed_at = Column(DateTime)
    meeting_notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    profile = relationship("Profile", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation")


class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    message_type = Column(SQLEnum(MessageType), nullable=False)
    
    # Message content
    content = Column(Text, nullable=False)
    subject = Column(String)  # For emails/LinkedIn messages
    
    # Message metadata
    is_sent = Column(String, default=False)  # Whether message was actually sent
    sent_at = Column(DateTime)
    response_received_at = Column(DateTime)
    response_content = Column(Text)
    
    # AI generation metadata
    generation_prompt = Column(Text)  # The prompt used to generate this message
    ai_confidence_score = Column(Integer)  # AI's confidence in message quality
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")


class ConversationCreate(BaseModel):
    profile_id: int
    subject: Optional[str] = None
    context: Optional[str] = None


class ConversationUpdate(BaseModel):
    status: Optional[ConversationStatus] = None
    subject: Optional[str] = None
    context: Optional[str] = None
    next_action: Optional[str] = None
    next_action_due: Optional[datetime] = None
    meeting_scheduled_at: Optional[datetime] = None
    meeting_completed_at: Optional[datetime] = None
    meeting_notes: Optional[str] = None


class MessageCreate(BaseModel):
    conversation_id: int
    message_type: MessageType
    content: str
    subject: Optional[str] = None
    generation_prompt: Optional[str] = None
    ai_confidence_score: Optional[int] = None


class MessageUpdate(BaseModel):
    is_sent: Optional[bool] = None
    sent_at: Optional[datetime] = None
    response_received_at: Optional[datetime] = None
    response_content: Optional[str] = None


class ConversationResponse(BaseModel):
    id: int
    profile_id: int
    status: ConversationStatus
    subject: Optional[str]
    context: Optional[str]
    next_action: Optional[str]
    next_action_due: Optional[datetime]
    meeting_scheduled_at: Optional[datetime]
    meeting_completed_at: Optional[datetime]
    meeting_notes: Optional[str]
    created_at: datetime
    updated_at: datetime
    messages: List['MessageResponse'] = []

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    message_type: MessageType
    content: str
    subject: Optional[str]
    is_sent: bool
    sent_at: Optional[datetime]
    response_received_at: Optional[datetime]
    response_content: Optional[str]
    generation_prompt: Optional[str]
    ai_confidence_score: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True