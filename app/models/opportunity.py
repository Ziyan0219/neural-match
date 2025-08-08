from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from enum import Enum

Base = declarative_base()


class OpportunityStatus(str, Enum):
    ACTIVE = "active"
    APPLIED = "applied"
    INTERVIEWING = "interviewing"
    OFFER = "offer"
    REJECTED = "rejected"
    EXPIRED = "expired"
    NOT_INTERESTED = "not_interested"


class OpportunitySource(str, Enum):
    LINKEDIN = "linkedin"
    COMPANY_WEBSITE = "company_website"
    REFERRAL = "referral"
    RECRUITER = "recruiter"
    OTHER = "other"


class Opportunity(Base):
    __tablename__ = "opportunities"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Job details
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String)
    job_url = Column(String)
    description = Column(Text)
    requirements = Column(JSON)  # List of requirements
    salary_range = Column(String)
    employment_type = Column(String)  # full-time, contract, internship, etc.
    
    # Opportunity metadata
    source = Column(String)  # linkedin, company_website, referral, etc.
    status = Column(String, default=OpportunityStatus.ACTIVE)
    relevance_score = Column(Float, default=0.0)  # AI-calculated relevance
    skill_match_percentage = Column(Float, default=0.0)
    
    # Related contacts
    referrer_profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=True)
    recruiter_info = Column(JSON)  # Contact information for recruiter
    
    # Application tracking
    applied_at = Column(DateTime)
    application_notes = Column(Text)
    interview_dates = Column(JSON)  # List of interview dates
    offer_received_at = Column(DateTime)
    offer_details = Column(JSON)
    
    # AI analysis
    why_good_match = Column(Text)  # AI explanation of why this is a good match
    suggested_approach = Column(Text)  # AI suggestion for how to approach
    key_talking_points = Column(JSON)  # List of points to mention in application
    
    # Timestamps
    discovered_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    referrer = relationship("Profile", foreign_keys=[referrer_profile_id])


class OpportunityCreate(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    job_url: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = []
    salary_range: Optional[str] = None
    employment_type: Optional[str] = None
    source: Optional[str] = None
    referrer_profile_id: Optional[int] = None
    expires_at: Optional[datetime] = None


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_url: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = None
    salary_range: Optional[str] = None
    employment_type: Optional[str] = None
    status: Optional[OpportunityStatus] = None
    relevance_score: Optional[float] = None
    skill_match_percentage: Optional[float] = None
    recruiter_info: Optional[Dict[str, Any]] = None
    applied_at: Optional[datetime] = None
    application_notes: Optional[str] = None
    interview_dates: Optional[List[datetime]] = None
    offer_received_at: Optional[datetime] = None
    offer_details: Optional[Dict[str, Any]] = None
    why_good_match: Optional[str] = None
    suggested_approach: Optional[str] = None
    key_talking_points: Optional[List[str]] = None
    expires_at: Optional[datetime] = None


class OpportunityResponse(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str]
    job_url: Optional[str]
    description: Optional[str]
    requirements: Optional[List[str]]
    salary_range: Optional[str]
    employment_type: Optional[str]
    source: Optional[str]
    status: str
    relevance_score: float
    skill_match_percentage: float
    referrer_profile_id: Optional[int]
    recruiter_info: Optional[Dict[str, Any]]
    applied_at: Optional[datetime]
    application_notes: Optional[str]
    interview_dates: Optional[List[datetime]]
    offer_received_at: Optional[datetime]
    offer_details: Optional[Dict[str, Any]]
    why_good_match: Optional[str]
    suggested_approach: Optional[str]
    key_talking_points: Optional[List[str]]
    discovered_at: datetime
    expires_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        from_attributes = True