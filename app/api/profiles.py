from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from loguru import logger

from app.core.database import get_db
from app.models.profile import Profile, ProfileCreate, ProfileUpdate, ProfileResponse
from app.people_discovery.discovery_engine import DiscoveryEngine
from app.research_analyzer.research_analyzer import ResearchAnalyzer

router = APIRouter()


@router.post("/discover", response_model=List[ProfileResponse])
async def discover_profiles(
    search_criteria: Dict[str, Any],
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db)
):
    """Discover new profiles based on search criteria"""
    try:
        discovery_engine = DiscoveryEngine()
        discovered = await discovery_engine.discover_profiles(
            search_criteria=search_criteria,
            limit=limit,
            save_to_db=True
        )
        
        # Return the discovered profiles
        profile_ids = [profile.get('linkedin_url') for profile in discovered if profile.get('linkedin_url')]
        profiles = db.query(Profile).filter(Profile.linkedin_url.in_(profile_ids)).all()
        
        return [ProfileResponse.from_orm(profile) for profile in profiles]
        
    except Exception as e:
        logger.error(f"Error discovering profiles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/discover/by-company")
async def discover_by_company(
    companies: List[str],
    positions: Optional[List[str]] = None,
    limit_per_company: int = 25,
    db: Session = Depends(get_db)
):
    """Discover profiles by target companies"""
    try:
        discovery_engine = DiscoveryEngine()
        discovered = await discovery_engine.discover_by_company(
            company_names=companies,
            positions=positions,
            limit_per_company=limit_per_company
        )
        
        return {
            "discovered_count": len(discovered),
            "companies_searched": companies,
            "top_profiles": discovered[:10]  # Return top 10 for preview
        }
        
    except Exception as e:
        logger.error(f"Error discovering by company: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[ProfileResponse])
def get_profiles(
    skip: int = 0,
    limit: int = 100,
    min_score: Optional[float] = None,
    company: Optional[str] = None,
    connection_status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get profiles with filtering"""
    query = db.query(Profile).filter(Profile.is_active == True)
    
    if min_score is not None:
        query = query.filter(Profile.relevance_score >= min_score)
    
    if company:
        query = query.filter(Profile.current_company.ilike(f"%{company}%"))
    
    if connection_status:
        query = query.filter(Profile.connection_status == connection_status)
    
    profiles = query.order_by(Profile.relevance_score.desc()).offset(skip).limit(limit).all()
    return [ProfileResponse.from_orm(profile) for profile in profiles]


@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    """Get a specific profile"""
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return ProfileResponse.from_orm(profile)


@router.put("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: int,
    profile_update: ProfileUpdate,
    db: Session = Depends(get_db)
):
    """Update a profile"""
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    for field, value in profile_update.dict(exclude_unset=True).items():
        setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    return ProfileResponse.from_orm(profile)


@router.post("/{profile_id}/analyze-research")
async def analyze_research(profile_id: int, db: Session = Depends(get_db)):
    """Analyze a profile's research background"""
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    try:
        research_analyzer = ResearchAnalyzer()
        profile_data = {
            'name': profile.name,
            'current_company': profile.current_company,
            'position': profile.position,
            'education': profile.education or []
        }
        
        analysis = await research_analyzer.analyze_researcher_profile(profile_data)
        
        # Update profile with research data
        profile.papers = analysis.get('recent_papers', [])
        profile.research_interests = analysis.get('research_keywords', [])
        db.commit()
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing research for profile {profile_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/discovery")
def get_discovery_stats(db: Session = Depends(get_db)):
    """Get discovery statistics"""
    try:
        discovery_engine = DiscoveryEngine()
        stats = discovery_engine.get_discovery_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error getting discovery stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-analyze")
async def batch_analyze_research(
    profile_ids: List[int],
    db: Session = Depends(get_db)
):
    """Batch analyze research for multiple profiles"""
    try:
        research_analyzer = ResearchAnalyzer()
        results = await research_analyzer.batch_analyze_researchers(profile_ids)
        
        return {
            "analyzed_count": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in batch research analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{profile_id}")
def delete_profile(profile_id: int, db: Session = Depends(get_db)):
    """Soft delete a profile"""
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    profile.is_active = False
    db.commit()
    
    return {"message": "Profile deleted successfully"}