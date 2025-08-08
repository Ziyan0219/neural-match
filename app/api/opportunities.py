from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from loguru import logger

from app.core.database import get_db
from app.models.opportunity import (
    Opportunity, OpportunityCreate, OpportunityUpdate, OpportunityResponse
)

router = APIRouter()


@router.post("/", response_model=OpportunityResponse)
def create_opportunity(
    opportunity: OpportunityCreate,
    db: Session = Depends(get_db)
):
    """Create a new opportunity"""
    db_opportunity = Opportunity(**opportunity.dict())
    db.add(db_opportunity)
    db.commit()
    db.refresh(db_opportunity)
    
    return OpportunityResponse.from_orm(db_opportunity)


@router.get("/", response_model=List[OpportunityResponse])
def get_opportunities(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    company: Optional[str] = None,
    min_relevance_score: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get opportunities with filtering"""
    query = db.query(Opportunity).filter(Opportunity.is_active == True)
    
    if status:
        query = query.filter(Opportunity.status == status)
    
    if company:
        query = query.filter(Opportunity.company.ilike(f"%{company}%"))
    
    if min_relevance_score is not None:
        query = query.filter(Opportunity.relevance_score >= min_relevance_score)
    
    opportunities = query.order_by(Opportunity.relevance_score.desc()).offset(skip).limit(limit).all()
    return [OpportunityResponse.from_orm(opp) for opp in opportunities]


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    """Get a specific opportunity"""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return OpportunityResponse.from_orm(opportunity)


@router.put("/{opportunity_id}", response_model=OpportunityResponse)
def update_opportunity(
    opportunity_id: int,
    opportunity_update: OpportunityUpdate,
    db: Session = Depends(get_db)
):
    """Update an opportunity"""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    for field, value in opportunity_update.dict(exclude_unset=True).items():
        setattr(opportunity, field, value)
    
    db.commit()
    db.refresh(opportunity)
    return OpportunityResponse.from_orm(opportunity)


@router.get("/active/high-priority")
def get_high_priority_opportunities(
    min_score: float = 70.0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get high priority active opportunities"""
    opportunities = db.query(Opportunity).filter(
        Opportunity.is_active == True,
        Opportunity.status == 'active',
        Opportunity.relevance_score >= min_score
    ).order_by(Opportunity.relevance_score.desc()).limit(limit).all()
    
    return [OpportunityResponse.from_orm(opp) for opp in opportunities]


@router.get("/by-referrer/{profile_id}")
def get_opportunities_by_referrer(
    profile_id: int,
    db: Session = Depends(get_db)
):
    """Get opportunities that could be referred by a specific profile"""
    opportunities = db.query(Opportunity).filter(
        Opportunity.referrer_profile_id == profile_id,
        Opportunity.is_active == True
    ).all()
    
    return [OpportunityResponse.from_orm(opp) for opp in opportunities]


@router.post("/{opportunity_id}/apply")
def apply_to_opportunity(
    opportunity_id: int,
    application_data: dict,
    db: Session = Depends(get_db)
):
    """Mark opportunity as applied and add application details"""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    opportunity.status = 'applied'
    opportunity.applied_at = datetime.utcnow()
    opportunity.application_notes = application_data.get('notes', '')
    
    db.commit()
    
    return {"message": "Application recorded successfully"}


@router.get("/stats/summary")
def get_opportunity_stats(db: Session = Depends(get_db)):
    """Get opportunity statistics"""
    total_opportunities = db.query(Opportunity).filter(Opportunity.is_active == True).count()
    
    active_opportunities = db.query(Opportunity).filter(
        Opportunity.is_active == True,
        Opportunity.status == 'active'
    ).count()
    
    applied_opportunities = db.query(Opportunity).filter(
        Opportunity.status == 'applied'
    ).count()
    
    interviewing_opportunities = db.query(Opportunity).filter(
        Opportunity.status == 'interviewing'
    ).count()
    
    high_relevance_opportunities = db.query(Opportunity).filter(
        Opportunity.is_active == True,
        Opportunity.relevance_score >= 70.0
    ).count()
    
    return {
        "total_opportunities": total_opportunities,
        "active_opportunities": active_opportunities,
        "applied_opportunities": applied_opportunities,
        "interviewing_opportunities": interviewing_opportunities,
        "high_relevance_opportunities": high_relevance_opportunities,
        "application_rate": (applied_opportunities / max(total_opportunities, 1)) * 100
    }


@router.delete("/{opportunity_id}")
def delete_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    """Soft delete an opportunity"""
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    opportunity.is_active = False
    db.commit()
    
    return {"message": "Opportunity deleted successfully"}