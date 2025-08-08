import asyncio
from typing import Dict, Any, List, Optional, Tuple
from loguru import logger

from .claude_client import ClaudeClient
from .message_templates import MessageTemplates, MessageType
from app.models.profile import Profile
from app.models.conversation import Conversation, Message, MessageCreate


class MessageGenerator:
    def __init__(self):
        self.claude = ClaudeClient()
        self.templates = MessageTemplates()
        
        # User profile for personalization
        self.user_profile = {
            'name': 'Neural AI Researcher',  # Should be configurable
            'background': 'Neural AI and Brain-Computer Interface Research',
            'current_work': 'Advancing neural interface technologies',
            'interests': ['Neural AI', 'BCI', 'Neurotechnology', 'Machine Learning'],
            'university': 'Carnegie Mellon University',  # If applicable
            'company': 'Neural AI Research Lab'  # Should be configurable
        }
    
    async def generate_personalized_message(self,
                                          target_profile: Dict[str, Any],
                                          message_type: MessageType,
                                          context: Optional[Dict[str, Any]] = None,
                                          research_analysis: Optional[Dict[str, Any]] = None,
                                          use_template: bool = True) -> Dict[str, Any]:
        """Generate a personalized message for a target profile"""
        
        context = context or {}
        
        # Build comprehensive prompt context
        prompt_context = self._build_prompt_context(
            target_profile, context, research_analysis
        )
        
        if use_template:
            # Use template-based approach with AI enhancement
            message_data = await self._generate_from_template(
                target_profile, message_type, prompt_context
            )
        else:
            # Use pure AI generation
            message_data = await self._generate_from_scratch(
                target_profile, message_type, prompt_context
            )
        
        # Score and potentially improve the message
        quality_score = await self.claude.score_message_quality(
            message_data['content'], prompt_context
        )
        
        # If quality is low, try to improve
        if quality_score.get('overall_score', 0) < 7:
            if quality_score.get('revised_message'):
                message_data['content'] = quality_score['revised_message']
                message_data['was_revised'] = True
        
        # Generate subject line if needed
        if message_type in [MessageType.INITIAL_MESSAGE, MessageType.FOLLOW_UP]:
            message_data['subject'] = await self.claude.generate_subject_line(
                message_data['content'], prompt_context
            )
        
        return {
            **message_data,
            'quality_score': quality_score,
            'generation_method': 'template' if use_template else 'ai',
            'target_profile_id': target_profile.get('id'),
            'message_type': message_type,
            'context': context
        }
    
    async def _generate_from_template(self,
                                    target_profile: Dict[str, Any],
                                    message_type: MessageType,
                                    context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate message using template with AI enhancement"""
        
        # Select best template variant
        variant = self.templates.suggest_template_variant(
            message_type, target_profile, context
        )
        
        template = self.templates.get_template(message_type, variant)
        
        if not template:
            logger.warning(f"No template found for {message_type}:{variant}")
            return await self._generate_from_scratch(target_profile, message_type, context)
        
        # Extract template variables
        required_vars = self.templates.get_template_variables(template)
        
        # Build variable context with AI assistance
        template_vars = await self._build_template_variables(
            target_profile, context, required_vars
        )
        
        # Format template
        base_message = self.templates.format_template(template, template_vars)
        
        # Enhance with AI for personalization
        enhancement_prompt = f"""
        Please enhance this template-based message to make it more personalized and natural:

        TEMPLATE MESSAGE:
        {base_message}

        TARGET PROFILE:
        - Name: {target_profile.get('name', 'N/A')}
        - Company: {target_profile.get('current_company', 'N/A')}
        - Position: {target_profile.get('position', 'N/A')}
        - Background: {target_profile.get('profile_summary', 'N/A')}

        RESEARCH INSIGHTS:
        {context.get('research_insights', 'None available')}

        Requirements:
        - Make it sound more natural and conversational
        - Add specific details from their profile when possible
        - Keep the same overall structure and intent
        - Ensure it's still appropriate for LinkedIn
        - Maximum 150 words

        Return only the enhanced message.
        """
        
        enhanced_message = await self.claude.generate_message(
            enhancement_prompt, max_tokens=800, temperature=0.7
        )
        
        return {
            'content': enhanced_message or base_message,
            'template_used': f"{message_type}:{variant}",
            'template_variables': template_vars
        }
    
    async def _generate_from_scratch(self,
                                   target_profile: Dict[str, Any],
                                   message_type: MessageType,
                                   context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate message entirely with AI"""
        
        prompt = self._build_ai_generation_prompt(target_profile, message_type, context)
        
        message_content = await self.claude.generate_message(
            prompt, max_tokens=1000, temperature=0.8
        )
        
        return {
            'content': message_content,
            'template_used': None,
            'ai_generated': True
        }
    
    def _build_prompt_context(self,
                            target_profile: Dict[str, Any],
                            context: Dict[str, Any],
                            research_analysis: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build comprehensive context for message generation"""
        
        prompt_context = {
            'target_name': target_profile.get('name', ''),
            'target_company': target_profile.get('current_company', ''),
            'target_position': target_profile.get('position', ''),
            'target_location': target_profile.get('location', ''),
            'target_summary': target_profile.get('profile_summary', ''),
            'mutual_connections': target_profile.get('mutual_connections', 0),
            'sender_name': self.user_profile['name'],
            'sender_background': self.user_profile['background'],
            **context
        }
        
        # Add research insights if available
        if research_analysis:
            prompt_context.update({
                'research_insights': research_analysis.get('research_insights', []),
                'collaboration_potential': research_analysis.get('collaboration_potential', {}),
                'conversation_starters': research_analysis.get('conversation_starters', []),
                'recent_papers': research_analysis.get('recent_papers', []),
                'neural_ai_alignment': research_analysis.get('neural_ai_alignment', 0),
            })
        
        return prompt_context
    
    async def _build_template_variables(self,
                                      target_profile: Dict[str, Any],
                                      context: Dict[str, Any],
                                      required_vars: List[str]) -> Dict[str, Any]:
        """Build template variables with AI assistance for missing values"""
        
        # Start with direct mapping
        var_mapping = {
            'name': target_profile.get('name', ''),
            'company': target_profile.get('current_company', ''),
            'position': target_profile.get('position', ''),
            'location': target_profile.get('location', ''),
            'sender_name': self.user_profile['name'],
            **context
        }
        
        # Find missing variables that need AI generation
        missing_vars = [var for var in required_vars if var not in var_mapping or not var_mapping[var]]
        
        if missing_vars:
            # Generate missing variables with AI
            generation_prompt = f"""
            Generate appropriate values for these message template variables:

            TARGET PROFILE:
            - Name: {target_profile.get('name', 'N/A')}
            - Company: {target_profile.get('current_company', 'N/A')}
            - Position: {target_profile.get('position', 'N/A')}
            - Summary: {target_profile.get('profile_summary', 'N/A')}

            MISSING VARIABLES: {missing_vars}

            For each missing variable, generate a relevant, professional value based on the profile.
            Return in JSON format: {{"variable_name": "value"}}

            Guidelines:
            - Keep values concise and relevant
            - Make them specific to this person's profile
            - Ensure professional tone
            """
            
            try:
                response = await self.claude.generate_message(generation_prompt, max_tokens=500)
                import json
                generated_vars = json.loads(response)
                var_mapping.update(generated_vars)
            except Exception as e:
                logger.error(f"Error generating template variables: {e}")
                # Fallback values
                for var in missing_vars:
                    var_mapping[var] = f"[{var}]"
        
        return var_mapping
    
    def _build_ai_generation_prompt(self,
                                  target_profile: Dict[str, Any],
                                  message_type: MessageType,
                                  context: Dict[str, Any]) -> str:
        """Build prompt for AI message generation"""
        
        message_purpose_map = {
            MessageType.CONNECTION_REQUEST: "Connect on LinkedIn",
            MessageType.INITIAL_MESSAGE: "Start a professional conversation",
            MessageType.FOLLOW_UP: "Follow up on previous message",
            MessageType.MEETING_REQUEST: "Request a meeting or call",
            MessageType.THANK_YOU: "Express gratitude",
            MessageType.COLLABORATION_PROPOSAL: "Propose collaboration",
            MessageType.CONGRATULATIONS: "Congratulate on achievement"
        }
        
        purpose = message_purpose_map.get(message_type, "Professional networking")
        
        prompt = f"""
        Write a professional LinkedIn message with the following requirements:

        PURPOSE: {purpose}
        
        TARGET PERSON:
        - Name: {target_profile.get('name', 'Professional')}
        - Company: {target_profile.get('current_company', 'N/A')}
        - Position: {target_profile.get('position', 'N/A')}
        - Background: {target_profile.get('profile_summary', 'N/A')[:200]}
        
        ABOUT ME (SENDER):
        - Name: {self.user_profile['name']}
        - Background: {self.user_profile['background']}
        - Current Work: {self.user_profile['current_work']}
        - Interests: {', '.join(self.user_profile['interests'])}
        
        CONTEXT:
        {context.get('additional_context', 'General networking outreach')}
        
        RESEARCH INSIGHTS:
        {context.get('research_insights', 'None available')}
        
        Requirements:
        - Professional but warm tone
        - Personal and specific to this person
        - Clear value proposition
        - Appropriate length (100-150 words)
        - Include a clear call to action
        - Mention specific commonalities or interests
        - Make it feel genuine, not templated
        
        Write only the message content, no subject line or additional formatting.
        """
        
        return prompt
    
    async def generate_multiple_variants(self,
                                       target_profile: Dict[str, Any],
                                       message_type: MessageType,
                                       context: Optional[Dict[str, Any]] = None,
                                       num_variants: int = 3) -> List[Dict[str, Any]]:
        """Generate multiple message variants for A/B testing"""
        
        variants = []
        
        # Generate with different approaches
        approaches = [
            {'use_template': True, 'temperature': 0.6},
            {'use_template': True, 'temperature': 0.8},
            {'use_template': False, 'temperature': 0.7}
        ]
        
        for i in range(min(num_variants, len(approaches))):
            approach = approaches[i]
            
            variant = await self.generate_personalized_message(
                target_profile=target_profile,
                message_type=message_type,
                context=context,
                use_template=approach['use_template']
            )
            
            variant['variant_id'] = i + 1
            variant['approach'] = approach
            variants.append(variant)
            
            # Small delay between generations
            await asyncio.sleep(0.5)
        
        return variants
    
    async def adapt_message_for_tone(self,
                                   message: str,
                                   target_tone: str,
                                   target_profile: Dict[str, Any]) -> str:
        """Adapt existing message for different tone"""
        
        # Suggest tone based on profile
        if not target_tone:
            target_tone = self._suggest_tone_from_profile(target_profile)
        
        return await self.claude.adapt_message_tone(message, target_tone)
    
    def _suggest_tone_from_profile(self, profile: Dict[str, Any]) -> str:
        """Suggest appropriate tone based on profile"""
        position = profile.get('position', '').lower()
        company = profile.get('current_company', '').lower()
        
        # Senior executives
        if any(title in position for title in ['ceo', 'cto', 'vp', 'director', 'president']):
            return 'formal'
        
        # Academics
        if any(title in position for title in ['professor', 'phd', 'researcher', 'postdoc']):
            return 'academic'
        
        # Startups
        if any(indicator in company for indicator in ['startup', 'inc', 'labs']):
            return 'casual'
        
        # Default
        return 'respectful'
    
    async def generate_follow_up_sequence(self,
                                        target_profile: Dict[str, Any],
                                        initial_message: str,
                                        context: Dict[str, Any],
                                        sequence_length: int = 3) -> List[Dict[str, Any]]:
        """Generate a sequence of follow-up messages"""
        
        follow_ups = []
        
        # Generate follow-up suggestions
        suggestions = await self.claude.generate_follow_up_suggestions(
            initial_message, context
        )
        
        for i, suggestion in enumerate(suggestions[:sequence_length]):
            follow_up = {
                'sequence_number': i + 1,
                'content': suggestion,
                'suggested_delay_days': (i + 1) * 7,  # 7, 14, 21 days
                'message_type': MessageType.FOLLOW_UP
            }
            
            # Generate subject line
            follow_up['subject'] = await self.claude.generate_subject_line(
                suggestion, context
            )
            
            follow_ups.append(follow_up)
        
        return follow_ups
    
    async def save_generated_message(self,
                                   message_data: Dict[str, Any],
                                   conversation_id: int) -> int:
        """Save generated message to database"""
        from app.core.database import get_db
        
        db = next(get_db())
        
        try:
            message_create = MessageCreate(
                conversation_id=conversation_id,
                message_type=message_data['message_type'],
                content=message_data['content'],
                subject=message_data.get('subject'),
                generation_prompt=message_data.get('context', {}),
                ai_confidence_score=int(message_data.get('quality_score', {}).get('overall_score', 5) * 10)
            )
            
            db_message = Message(**message_create.dict())
            db.add(db_message)
            db.commit()
            db.refresh(db_message)
            
            return db_message.id
            
        except Exception as e:
            logger.error(f"Error saving message to database: {e}")
            db.rollback()
            raise
        finally:
            db.close()