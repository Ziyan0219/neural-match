import asyncio
from typing import Dict, Any, List, Optional
from anthropic import AsyncAnthropic
from loguru import logger
from config.settings import settings


class ClaudeClient:
    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-3-sonnet-20240229"
        
    async def generate_message(self, 
                             prompt: str, 
                             max_tokens: int = 1000,
                             temperature: float = 0.7) -> str:
        """Generate a message using Claude API"""
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extract text from response
            if response.content and len(response.content) > 0:
                return response.content[0].text.strip()
            else:
                logger.error("Empty response from Claude API")
                return ""
                
        except Exception as e:
            logger.error(f"Error generating message with Claude: {e}")
            raise
    
    async def generate_multiple_messages(self, 
                                       prompts: List[str], 
                                       max_tokens: int = 1000,
                                       temperature: float = 0.7,
                                       delay_between_requests: float = 1.0) -> List[str]:
        """Generate multiple messages with rate limiting"""
        messages = []
        
        for prompt in prompts:
            try:
                message = await self.generate_message(prompt, max_tokens, temperature)
                messages.append(message)
                
                # Rate limiting
                if delay_between_requests > 0:
                    await asyncio.sleep(delay_between_requests)
                    
            except Exception as e:
                logger.error(f"Error generating message: {e}")
                messages.append("")
        
        return messages
    
    async def score_message_quality(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Use Claude to score message quality and provide feedback"""
        scoring_prompt = f"""
        Please evaluate the following networking message for quality and effectiveness:

        MESSAGE TO EVALUATE:
        {message}

        CONTEXT:
        - Target profile: {context.get('target_name', 'N/A')}
        - Target company: {context.get('target_company', 'N/A')}
        - Target position: {context.get('target_position', 'N/A')}
        - Message type: {context.get('message_type', 'connection_request')}
        - Sender background: Neural AI researcher/professional

        Please provide a score from 1-10 and feedback in the following JSON format:
        {{
            "overall_score": <score_1_to_10>,
            "personalization_score": <score_1_to_10>,
            "professionalism_score": <score_1_to_10>,
            "clarity_score": <score_1_to_10>,
            "engagement_score": <score_1_to_10>,
            "length_appropriateness": <score_1_to_10>,
            "strengths": ["list", "of", "strengths"],
            "improvements": ["list", "of", "suggested", "improvements"],
            "revised_message": "optional improved version if score < 7"
        }}

        Focus on:
        - Personal relevance and connection
        - Professional tone without being stiff
        - Clear value proposition
        - Appropriate length (not too long/short)
        - Call to action
        """
        
        try:
            response = await self.generate_message(scoring_prompt, max_tokens=1500, temperature=0.3)
            
            # Try to parse JSON response
            import json
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                logger.error("Failed to parse Claude scoring response as JSON")
                return {
                    "overall_score": 5,
                    "error": "Failed to parse scoring response",
                    "raw_response": response
                }
                
        except Exception as e:
            logger.error(f"Error scoring message quality: {e}")
            return {
                "overall_score": 5,
                "error": str(e)
            }
    
    async def generate_subject_line(self, message_content: str, context: Dict[str, Any]) -> str:
        """Generate an appropriate subject line for the message"""
        prompt = f"""
        Generate a compelling subject line for this LinkedIn connection request or message:

        MESSAGE CONTENT:
        {message_content}

        CONTEXT:
        - Target: {context.get('target_name', 'Professional')}
        - Company: {context.get('target_company', 'N/A')}
        - Position: {context.get('target_position', 'N/A')}
        - Message Type: {context.get('message_type', 'connection_request')}

        Requirements:
        - Keep it under 50 characters
        - Make it personal and relevant
        - Professional but engaging
        - Avoid spam-like language
        - Should entice them to read the full message

        Return only the subject line, nothing else.
        """
        
        try:
            subject = await self.generate_message(prompt, max_tokens=100, temperature=0.7)
            return subject.strip().strip('"')
        except Exception as e:
            logger.error(f"Error generating subject line: {e}")
            return "Connection Request"
    
    async def adapt_message_tone(self, message: str, target_tone: str) -> str:
        """Adapt message to a specific tone"""
        tone_descriptions = {
            'formal': 'very professional and formal, suitable for senior executives',
            'casual': 'friendly and approachable, like talking to a colleague',
            'academic': 'scholarly and research-focused, suitable for professors',
            'enthusiastic': 'energetic and excited, showing genuine interest',
            'respectful': 'humble and respectful, acknowledging their expertise'
        }
        
        tone_desc = tone_descriptions.get(target_tone, target_tone)
        
        prompt = f"""
        Please rewrite the following message to have a {tone_desc} tone:

        ORIGINAL MESSAGE:
        {message}

        Requirements:
        - Maintain the core message and intent
        - Keep the same approximate length
        - Ensure it's still appropriate for LinkedIn networking
        - Make it sound natural, not forced

        Return only the rewritten message.
        """
        
        try:
            adapted_message = await self.generate_message(prompt, max_tokens=800, temperature=0.6)
            return adapted_message.strip()
        except Exception as e:
            logger.error(f"Error adapting message tone: {e}")
            return message
    
    async def generate_follow_up_suggestions(self, 
                                           original_message: str, 
                                           context: Dict[str, Any],
                                           response_received: Optional[str] = None) -> List[str]:
        """Generate follow-up message suggestions"""
        if response_received:
            prompt = f"""
            Generate 3 appropriate follow-up messages based on this conversation:

            ORIGINAL MESSAGE:
            {original_message}

            THEIR RESPONSE:
            {response_received}

            CONTEXT:
            - Target: {context.get('target_name', 'N/A')}
            - Company: {context.get('target_company', 'N/A')}
            - Position: {context.get('target_position', 'N/A')}

            Generate 3 different follow-up approaches:
            1. A response that continues the conversation naturally
            2. A message suggesting a specific next step (call, meeting, etc.)
            3. A message sharing something valuable (resource, connection, etc.)

            Format as a JSON array of strings.
            """
        else:
            prompt = f"""
            Generate 3 follow-up messages for someone who hasn't responded to this initial message:

            ORIGINAL MESSAGE:
            {original_message}

            CONTEXT:
            - Target: {context.get('target_name', 'N/A')}
            - Company: {context.get('target_company', 'N/A')}
            - Time since original: {context.get('days_since_original', 7)} days

            Generate 3 different follow-up approaches:
            1. A gentle reminder with additional value
            2. A different angle or conversation starter
            3. A brief check-in with new information

            Keep them concise and not pushy.
            Format as a JSON array of strings.
            """
        
        try:
            response = await self.generate_message(prompt, max_tokens=1000, temperature=0.8)
            
            import json
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # Fallback: split by numbered lines
                lines = response.strip().split('\n')
                suggestions = []
                for line in lines:
                    if line.strip() and (line.strip().startswith(('1.', '2.', '3.')) or len(line.strip()) > 20):
                        clean_line = line.strip()
                        # Remove numbering
                        clean_line = clean_line.lstrip('123456789. ')
                        if clean_line:
                            suggestions.append(clean_line)
                
                return suggestions[:3]
                
        except Exception as e:
            logger.error(f"Error generating follow-up suggestions: {e}")
            return [
                "Hi again! I hope you're doing well. I wanted to circle back on my previous message.",
                "I came across an interesting article about [relevant topic] and thought you might find it valuable.",
                "Would love to hear your thoughts on the current trends in our field when you have a moment."
            ]