from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Dict, Any, List
from datetime import datetime, timedelta
from loguru import logger

from app.core.database import get_db
from app.models.profile import Profile
from app.models.conversation import Conversation, Message
from app.models.opportunity import Opportunity
from app.models.interaction import Interaction

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get comprehensive dashboard statistics"""
    try:
        # Profile statistics
        total_profiles = db.query(Profile).filter(Profile.is_active == True).count()
        high_priority_profiles = db.query(Profile).filter(
            Profile.is_active == True,
            Profile.relevance_score >= 80
        ).count()
        connected_profiles = db.query(Profile).filter(
            Profile.connection_status == 'connected'
        ).count()
        pending_connections = db.query(Profile).filter(
            Profile.connection_status == 'pending'
        ).count()
        
        # Conversation statistics
        active_conversations = db.query(Conversation).filter(
            Conversation.status.in_(['initiated', 'ongoing'])
        ).count()
        total_messages = db.query(Message).count()
        
        # Opportunity statistics
        active_opportunities = db.query(Opportunity).filter(
            Opportunity.is_active == True,
            Opportunity.status == 'active'
        ).count()
        applied_opportunities = db.query(Opportunity).filter(
            Opportunity.status == 'applied'
        ).count()
        
        # Calculate rates
        connection_rate = (connected_profiles / max(connected_profiles + pending_connections, 1)) * 100
        response_rate = db.query(Message).filter(Message.response_received == True).count()
        total_sent_messages = db.query(Message).filter(Message.is_sent == True).count()
        message_response_rate = (response_rate / max(total_sent_messages, 1)) * 100
        
        return {
            "profiles": {
                "total": total_profiles,
                "high_priority": high_priority_profiles,
                "connected": connected_profiles,
                "pending_connections": pending_connections,
                "connection_rate": round(connection_rate, 2)
            },
            "conversations": {
                "active": active_conversations,
                "total_messages": total_messages,
                "response_rate": round(message_response_rate, 2)
            },
            "opportunities": {
                "active": active_opportunities,
                "applied": applied_opportunities,
                "application_rate": round((applied_opportunities / max(active_opportunities + applied_opportunities, 1)) * 100, 2)
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/network-growth")
def get_network_growth(days: int = 30, db: Session = Depends(get_db)):
    """Get network growth over time"""
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get daily connection counts
        daily_connections = db.query(
            func.date(Profile.connection_accepted_at).label('date'),
            func.count(Profile.id).label('connections')
        ).filter(
            Profile.connection_accepted_at >= cutoff_date,
            Profile.connection_status == 'connected'
        ).group_by(func.date(Profile.connection_accepted_at)).all()
        
        # Get daily profile discoveries
        daily_discoveries = db.query(
            func.date(Profile.created_at).label('date'),
            func.count(Profile.id).label('discoveries')
        ).filter(
            Profile.created_at >= cutoff_date
        ).group_by(func.date(Profile.created_at)).all()
        
        return {
            "connections_over_time": [
                {"date": str(item.date), "count": item.connections}
                for item in daily_connections
            ],
            "discoveries_over_time": [
                {"date": str(item.date), "count": item.discoveries}
                for item in daily_discoveries
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting network growth: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/message-effectiveness")
def get_message_effectiveness(db: Session = Depends(get_db)):
    """Analyze message effectiveness"""
    try:
        # Response rates by message type
        message_stats = db.query(
            Message.message_type,
            func.count(Message.id).label('total_sent'),
            func.sum(func.cast(Message.response_received, db.Integer)).label('responses')
        ).filter(
            Message.is_sent == True
        ).group_by(Message.message_type).all()
        
        # AI confidence vs response rate
        confidence_analysis = db.query(
            func.case(
                [(Message.ai_confidence_score >= 80, 'high'),
                 (Message.ai_confidence_score >= 60, 'medium')],
                else_='low'
            ).label('confidence_level'),
            func.count(Message.id).label('total'),
            func.sum(func.cast(Message.response_received, db.Integer)).label('responses')
        ).filter(
            Message.is_sent == True,
            Message.ai_confidence_score.isnot(None)
        ).group_by('confidence_level').all()
        
        # Best performing messages
        top_messages = db.query(Message).filter(
            Message.is_sent == True,
            Message.response_received == True,
            Message.ai_confidence_score >= 70
        ).order_by(desc(Message.ai_confidence_score)).limit(5).all()
        
        return {
            "response_rates_by_type": [
                {
                    "message_type": stat.message_type,
                    "total_sent": stat.total_sent,
                    "responses": stat.responses or 0,
                    "response_rate": round((stat.responses or 0) / max(stat.total_sent, 1) * 100, 2)
                }
                for stat in message_stats
            ],
            "confidence_vs_response": [
                {
                    "confidence_level": stat.confidence_level,
                    "total": stat.total,
                    "responses": stat.responses or 0,
                    "response_rate": round((stat.responses or 0) / max(stat.total, 1) * 100, 2)
                }
                for stat in confidence_analysis
            ],
            "top_performing_messages": [
                {
                    "id": msg.id,
                    "type": msg.message_type,
                    "confidence_score": msg.ai_confidence_score,
                    "content_preview": msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
                }
                for msg in top_messages
            ]
        }
        
    except Exception as e:
        logger.error(f"Error analyzing message effectiveness: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/target-analysis")
def get_target_analysis(db: Session = Depends(get_db)):
    """Analyze target profile characteristics"""
    try:
        # Company distribution
        company_stats = db.query(
            Profile.current_company,
            func.count(Profile.id).label('count'),
            func.avg(Profile.relevance_score).label('avg_score')
        ).filter(
            Profile.is_active == True,
            Profile.current_company.isnot(None)
        ).group_by(Profile.current_company).order_by(desc('count')).limit(10).all()
        
        # Score distribution
        score_ranges = db.query(
            func.case(
                [(Profile.relevance_score >= 80, 'high (80+)'),
                 (Profile.relevance_score >= 60, 'medium (60-79)'),
                 (Profile.relevance_score >= 40, 'low (40-59)')],
                else_='very_low (<40)'
            ).label('score_range'),
            func.count(Profile.id).label('count')
        ).filter(Profile.is_active == True).group_by('score_range').all()
        
        # Connection success by score
        connection_by_score = db.query(
            func.case(
                [(Profile.relevance_score >= 80, 'high'),
                 (Profile.relevance_score >= 60, 'medium')],
                else_='low'
            ).label('score_category'),
            func.count(Profile.id).label('total'),
            func.sum(func.case([(Profile.connection_status == 'connected', 1)], else_=0)).label('connected')
        ).filter(Profile.is_active == True).group_by('score_category').all()
        
        return {
            "top_companies": [
                {
                    "company": stat.current_company,
                    "profile_count": stat.count,
                    "avg_relevance_score": round(stat.avg_score, 2)
                }
                for stat in company_stats
            ],
            "score_distribution": [
                {
                    "score_range": stat.score_range,
                    "count": stat.count
                }
                for stat in score_ranges
            ],
            "connection_success_by_score": [
                {
                    "score_category": stat.score_category,
                    "total_profiles": stat.total,
                    "connected": stat.connected,
                    "connection_rate": round((stat.connected / max(stat.total, 1)) * 100, 2)
                }
                for stat in connection_by_score
            ]
        }
        
    except Exception as e:
        logger.error(f"Error in target analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/research-insights")
def get_research_insights(db: Session = Depends(get_db)):
    """Get insights about research profiles"""
    try:
        # Profiles with research background
        research_profiles = db.query(Profile).filter(
            Profile.papers.isnot(None),
            Profile.is_active == True
        ).count()
        
        # Most common research interests
        # This would need a more complex query to extract from JSON arrays
        # For now, return a simplified version
        
        return {
            "profiles_with_research": research_profiles,
            "research_coverage": round((research_profiles / max(db.query(Profile).filter(Profile.is_active == True).count(), 1)) * 100, 2),
            "top_research_areas": [
                "Brain-Computer Interface",
                "Neural Networks",
                "Machine Learning",
                "Neurotechnology",
                "Computational Neuroscience"
            ]  # This should be dynamically generated
        }
        
    except Exception as e:
        logger.error(f"Error getting research insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/roi-analysis")
def get_roi_analysis(db: Session = Depends(get_db)):
    """Analyze return on investment for networking efforts"""
    try:
        # Time investment (approximate)
        total_messages = db.query(Message).filter(Message.is_sent == True).count()
        estimated_time_per_message = 5  # minutes
        total_time_invested = total_messages * estimated_time_per_message
        
        # Outcomes
        successful_connections = db.query(Profile).filter(
            Profile.connection_status == 'connected'
        ).count()
        
        scheduled_meetings = db.query(Conversation).filter(
            Conversation.meeting_scheduled_at.isnot(None)
        ).count()
        
        job_applications = db.query(Opportunity).filter(
            Opportunity.status == 'applied'
        ).count()
        
        return {
            "time_investment": {
                "total_minutes": total_time_invested,
                "total_hours": round(total_time_invested / 60, 1),
                "messages_sent": total_messages
            },
            "outcomes": {
                "successful_connections": successful_connections,
                "scheduled_meetings": scheduled_meetings,
                "job_applications": job_applications
            },
            "efficiency_metrics": {
                "connections_per_hour": round(successful_connections / max(total_time_invested / 60, 1), 2),
                "meetings_per_100_messages": round((scheduled_meetings / max(total_messages, 1)) * 100, 2),
                "applications_per_connection": round(job_applications / max(successful_connections, 1), 2)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in ROI analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))