from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from loguru import logger

from app.core.database import get_db
from app.models.conversation import (
    Conversation, ConversationCreate, ConversationUpdate, ConversationResponse,
    Message, MessageCreate, MessageUpdate, MessageResponse, MessageType
)
from app.models.profile import Profile
from app.message_generator.message_generator import MessageGenerator

router = APIRouter()


@router.post("/", response_model=ConversationResponse)
def create_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation"""
    # Verify profile exists
    profile = db.query(Profile).filter(Profile.id == conversation.profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    db_conversation = Conversation(**conversation.dict())
    db.add(db_conversation)
    db.commit()
    db.refresh(db_conversation)
    
    return ConversationResponse.from_orm(db_conversation)


@router.get("/", response_model=List[ConversationResponse])
def get_conversations(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get conversations with filtering"""
    query = db.query(Conversation)
    
    if status:
        query = query.filter(Conversation.status == status)
    
    conversations = query.offset(skip).limit(limit).all()
    return [ConversationResponse.from_orm(conv) for conv in conversations]


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Get a specific conversation with all messages"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return ConversationResponse.from_orm(conversation)


@router.put("/{conversation_id}", response_model=ConversationResponse)
def update_conversation(
    conversation_id: int,
    conversation_update: ConversationUpdate,
    db: Session = Depends(get_db)
):
    """Update a conversation"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    for field, value in conversation_update.dict(exclude_unset=True).items():
        setattr(conversation, field, value)
    
    db.commit()
    db.refresh(conversation)
    return ConversationResponse.from_orm(conversation)


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
def create_message(
    conversation_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    """Create a new message in a conversation"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    message.conversation_id = conversation_id
    db_message = Message(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    return MessageResponse.from_orm(db_message)


@router.post("/{conversation_id}/generate-message")
async def generate_message(
    conversation_id: int,
    generation_request: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """Generate a personalized message for this conversation"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    profile = db.query(Profile).filter(Profile.id == conversation.profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    try:
        message_generator = MessageGenerator()
        
        # Build target profile data
        target_profile = {
            'id': profile.id,
            'name': profile.name,
            'current_company': profile.current_company,
            'position': profile.position,
            'location': profile.location,
            'profile_summary': profile.profile_summary,
            'education': profile.education or [],
            'research_interests': profile.research_interests or [],
            'mutual_connections': profile.mutual_connections,
            'relevance_score': profile.relevance_score
        }
        
        # Extract message type and context
        message_type = MessageType(generation_request.get('message_type', 'initial_message'))
        context = generation_request.get('context', {})
        
        # Generate message
        generated_message = await message_generator.generate_personalized_message(
            target_profile=target_profile,
            message_type=message_type,
            context=context,
            research_analysis=generation_request.get('research_analysis')
        )
        
        # Save to database
        message_id = await message_generator.save_generated_message(
            generated_message, conversation_id
        )
        
        return {
            "message_id": message_id,
            "generated_message": generated_message
        }
        
    except Exception as e:
        logger.error(f"Error generating message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{conversation_id}/generate-variants")
async def generate_message_variants(
    conversation_id: int,
    generation_request: Dict[str, Any],
    num_variants: int = 3,
    db: Session = Depends(get_db)
):
    """Generate multiple message variants for A/B testing"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    profile = db.query(Profile).filter(Profile.id == conversation.profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    try:
        message_generator = MessageGenerator()
        
        target_profile = {
            'id': profile.id,
            'name': profile.name,
            'current_company': profile.current_company,
            'position': profile.position,
            'profile_summary': profile.profile_summary,
            'education': profile.education or []
        }
        
        message_type = MessageType(generation_request.get('message_type', 'initial_message'))
        context = generation_request.get('context', {})
        
        variants = await message_generator.generate_multiple_variants(
            target_profile=target_profile,
            message_type=message_type,
            context=context,
            num_variants=num_variants
        )
        
        return {"variants": variants}
        
    except Exception as e:
        logger.error(f"Error generating message variants: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{conversation_id}/follow-up-sequence")
async def generate_follow_up_sequence(
    conversation_id: int,
    sequence_request: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """Generate a follow-up message sequence"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    profile = db.query(Profile).filter(Profile.id == conversation.profile_id).first()
    
    try:
        message_generator = MessageGenerator()
        
        target_profile = {
            'name': profile.name,
            'current_company': profile.current_company,
            'position': profile.position
        }
        
        initial_message = sequence_request.get('initial_message', '')
        context = sequence_request.get('context', {})
        sequence_length = sequence_request.get('sequence_length', 3)
        
        sequence = await message_generator.generate_follow_up_sequence(
            target_profile=target_profile,
            initial_message=initial_message,
            context=context,
            sequence_length=sequence_length
        )
        
        return {"follow_up_sequence": sequence}
        
    except Exception as e:
        logger.error(f"Error generating follow-up sequence: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get all messages in a conversation"""
    messages = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at).all()
    return [MessageResponse.from_orm(msg) for msg in messages]


@router.put("/messages/{message_id}", response_model=MessageResponse)
def update_message(
    message_id: int,
    message_update: MessageUpdate,
    db: Session = Depends(get_db)
):
    """Update a message (e.g., mark as sent, add response)"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    for field, value in message_update.dict(exclude_unset=True).items():
        setattr(message, field, value)
    
    db.commit()
    db.refresh(message)
    return MessageResponse.from_orm(message)


@router.get("/due-for-followup")
def get_conversations_due_for_followup(db: Session = Depends(get_db)):
    """Get conversations that are due for follow-up"""
    from datetime import datetime
    
    current_time = datetime.utcnow()
    conversations = db.query(Conversation).filter(
        Conversation.next_action_due <= current_time,
        Conversation.status.in_(['initiated', 'ongoing'])
    ).all()
    
    return [ConversationResponse.from_orm(conv) for conv in conversations]