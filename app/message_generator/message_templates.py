from typing import Dict, Any, List, Optional
from enum import Enum


class MessageType(str, Enum):
    CONNECTION_REQUEST = "connection_request"
    INITIAL_MESSAGE = "initial_message"
    FOLLOW_UP = "follow_up"
    MEETING_REQUEST = "meeting_request"
    THANK_YOU = "thank_you"
    INTRODUCTION = "introduction"
    REFERRAL_REQUEST = "referral_request"
    INFORMATION_REQUEST = "information_request"
    COLLABORATION_PROPOSAL = "collaboration_proposal"
    CONGRATULATIONS = "congratulations"
    HOLIDAY_GREETING = "holiday_greeting"
    PAPER_DISCUSSION = "paper_discussion"
    CONFERENCE_FOLLOWUP = "conference_followup"


class MessageTemplates:
    def __init__(self):
        self.templates = {
            MessageType.CONNECTION_REQUEST: {
                'cmu_alumni': """
                Hi {name},
                
                Fellow CMU alum here! I noticed your work in {field} at {company} and found it fascinating, especially your focus on {specific_interest}. I'm currently working in neural AI and would love to connect with someone who shares similar interests and our Carnegie Mellon background.
                
                Would be great to connect and potentially share insights about the intersection of {common_interest} and neural technologies.
                
                Best regards,
                {sender_name}
                """,
                
                'research_focused': """
                Hi {name},
                
                I came across your research on {research_topic} and was impressed by your approach to {specific_aspect}. Your work on {paper_title} particularly caught my attention as it relates closely to my research in neural AI and brain-computer interfaces.
                
                I'd love to connect and learn more about your perspective on {shared_topic}.
                
                Best,
                {sender_name}
                """,
                
                'company_focused': """
                Hi {name},
                
                I've been following {company}'s work in {company_focus} and noticed your role as {position}. Your background in {background_area} is exactly the kind of expertise I'm hoping to learn more about, especially as it applies to neural AI applications.
                
                Would love to connect and exchange ideas about the future of {industry_area}.
                
                Best regards,
                {sender_name}
                """,
                
                'mutual_connection': """
                Hi {name},
                
                {mutual_connection_name} suggested I reach out to you! They mentioned your expertise in {expertise_area} and thought we'd have great synergy given my work in neural AI and brain-computer interfaces.
                
                I'd love to connect and learn more about your work at {company}.
                
                Best,
                {sender_name}
                """,
                
                'conference_meeting': """
                Hi {name},
                
                Great meeting you at {conference_name}! I really enjoyed our conversation about {discussion_topic}. Your insights on {specific_insight} were particularly thought-provoking.
                
                I'd love to stay connected and continue our discussion about {follow_up_topic}.
                
                Best regards,
                {sender_name}
                """,
                
                'general_networking': """
                Hi {name},
                
                I'm building my network of professionals in the neural AI space and was impressed by your background at {company}. Your experience with {relevant_experience} is exactly the kind of perspective I'm looking to learn from.
                
                Would love to connect and potentially share insights about the industry.
                
                Best,
                {sender_name}
                """
            },
            
            MessageType.INITIAL_MESSAGE: {
                'research_discussion': """
                Hi {name},
                
                I hope this message finds you well! I've been diving deep into your research on {research_area} and found your paper on "{paper_title}" particularly insightful. The way you approached {methodology} really resonated with my own work in neural signal processing.
                
                I'm curious about your thoughts on {specific_question}. In my recent work on {my_work_area}, I've been exploring similar challenges and would love to get your perspective.
                
                Would you be open to a brief chat sometime? I'd be happy to share some of my findings as well.
                
                Best regards,
                {sender_name}
                """,
                
                'collaboration_inquiry': """
                Hi {name},
                
                Thank you for connecting! I've been following your work at {company} and am particularly intrigued by your projects involving {project_area}. 
                
                I'm currently working on {my_project} and believe there might be some interesting synergies, particularly around {overlap_area}. Your expertise in {their_expertise} could be incredibly valuable for {specific_application}.
                
                Would you be interested in exploring potential collaboration opportunities? I'd be happy to share more details about what I'm working on.
                
                Looking forward to hearing from you!
                
                Best,
                {sender_name}
                """,
                
                'information_seeking': """
                Hi {name},
                
                Thanks for connecting! I'm reaching out because I'm really interested in learning more about {topic_of_interest}, and your experience at {company} makes you one of the best people to ask.
                
                Specifically, I'm curious about {specific_question}. I'm working on {my_context} and trying to understand {what_to_understand}.
                
                Would you have 15-20 minutes for a quick call sometime? I'd really appreciate your insights, and I'd be happy to share what I'm learning in the neural AI space as well.
                
                Best regards,
                {sender_name}
                """
            },
            
            MessageType.MEETING_REQUEST: {
                'coffee_chat': """
                Hi {name},
                
                I hope you're doing well! I've really enjoyed our LinkedIn conversations about {previous_topic}. 
                
                I was wondering if you'd be up for grabbing coffee sometime? I'd love to continue our discussion about {discussion_topic} in person, and I think you'd find some of my recent work on {my_work} interesting as well.
                
                I'm pretty flexible on timing - would any time next week work for you?
                
                Best,
                {sender_name}
                """,
                
                'video_call': """
                Hi {name},
                
                Thank you for the engaging conversation about {previous_topic}! Your perspective on {specific_insight} really got me thinking.
                
                Would you be open to a 30-minute video call to dive deeper into {call_topic}? I have some ideas about {my_ideas} that I think would benefit from your expertise, and I'd love to hear more about {their_work}.
                
                I'm free {time_options} - does any of that work for you?
                
                Looking forward to it!
                
                Best regards,
                {sender_name}
                """,
                
                'conference_meeting': """
                Hi {name},
                
                I saw that you'll be attending {conference_name} as well! Since we've been having such great conversations about {topic}, I was wondering if you'd like to meet up while we're both there.
                
                Maybe we could grab lunch on {date} or meet for coffee between sessions? I'd love to continue our discussion about {specific_topic} and share some updates on {my_project}.
                
                Let me know if that interests you!
                
                Best,
                {sender_name}
                """
            },
            
            MessageType.FOLLOW_UP: {
                'no_response_gentle': """
                Hi {name},
                
                I hope you're doing well! I know you must be incredibly busy, but I wanted to follow up on my previous message about {previous_topic}.
                
                I recently came across {new_information} and thought you might find it relevant to your work on {their_work}. 
                
                No pressure at all, but if you ever have a few minutes to chat about {discussion_topic}, I'd really appreciate it.
                
                Best regards,
                {sender_name}
                """,
                
                'value_add_followup': """
                Hi {name},
                
                I wanted to share this with you: {valuable_resource}. After our conversation about {previous_topic}, I thought this might be particularly relevant to your work at {company}.
                
                {brief_description_of_resource}
                
                Hope you find it useful! Always happy to exchange insights about {shared_interest}.
                
                Best,
                {sender_name}
                """,
                
                'after_connection_acceptance': """
                Hi {name},
                
                Thanks for connecting! I'm excited to be part of your professional network.
                
                As I mentioned, I'm working in the neural AI space and am always interested in learning from professionals like you who are pushing the boundaries in {their_field}.
                
                Would love to hear more about what you're working on at {company} when you have a moment.
                
                Best regards,
                {sender_name}
                """
            },
            
            MessageType.THANK_YOU: {
                'after_meeting': """
                Hi {name},
                
                Thank you so much for taking the time to chat today! I really appreciated your insights on {discussion_topics}, especially your thoughts on {specific_insight}.
                
                {follow_up_action}
                
                I hope we can continue the conversation soon, and please don't hesitate to reach out if there's anything I can help you with.
                
                Best regards,
                {sender_name}
                """,
                
                'after_introduction': """
                Hi {name},
                
                Thank you for introducing me to {introduction_person}! It was exactly the kind of connection I was hoping for.
                
                {outcome_of_introduction}
                
                I really appreciate you taking the time to make that happen. Please let me know if there's ever anything I can do to return the favor.
                
                Best,
                {sender_name}
                """,
                
                'after_advice': """
                Hi {name},
                
                I wanted to thank you again for the advice about {advice_topic}. Your suggestion to {specific_advice} was spot on, and I've already started implementing it.
                
                {result_of_advice}
                
                I really appreciate you sharing your expertise. It's professionals like you who make this industry so great to work in.
                
                Best regards,
                {sender_name}
                """
            },
            
            MessageType.CONGRATULATIONS: {
                'new_job': """
                Hi {name},
                
                Congratulations on your new role as {new_position} at {new_company}! I saw the announcement on LinkedIn and wanted to reach out.
                
                {personalized_comment}
                
                I'm sure you'll do amazing things in this new position. Would love to catch up sometime and hear more about what you'll be working on.
                
                Best wishes,
                {sender_name}
                """,
                
                'publication': """
                Hi {name},
                
                Congratulations on your recent publication in {journal}! I just read "{paper_title}" and found it incredibly insightful, particularly your approach to {specific_aspect}.
                
                {specific_comment_on_paper}
                
                This work really advances our understanding of {field_area}. Looking forward to seeing how this research develops further!
                
                Best regards,
                {sender_name}
                """,
                
                'award_recognition': """
                Hi {name},
                
                Congratulations on receiving {award_name}! I saw the announcement and wanted to reach out - it's such a well-deserved recognition of your contributions to {field}.
                
                Your work on {specific_work} has been truly groundbreaking, and this recognition is long overdue.
                
                Hope to celebrate with you at {upcoming_event} if you'll be there!
                
                Best,
                {sender_name}
                """
            }
        }
    
    def get_template(self, message_type: MessageType, template_variant: str) -> str:
        """Get a specific template"""
        return self.templates.get(message_type, {}).get(template_variant, "")
    
    def get_available_variants(self, message_type: MessageType) -> List[str]:
        """Get available template variants for a message type"""
        return list(self.templates.get(message_type, {}).keys())
    
    def format_template(self, template: str, context: Dict[str, Any]) -> str:
        """Format a template with provided context"""
        try:
            return template.format(**context)
        except KeyError as e:
            return f"Template formatting error: Missing key {e}"
    
    def get_template_variables(self, template: str) -> List[str]:
        """Extract required variables from a template"""
        import re
        variables = re.findall(r'\{(\w+)\}', template)
        return list(set(variables))
    
    def suggest_template_variant(self, 
                                message_type: MessageType, 
                                target_profile: Dict[str, Any], 
                                context: Dict[str, Any]) -> str:
        """Suggest the best template variant based on context"""
        
        if message_type == MessageType.CONNECTION_REQUEST:
            # Check for CMU connection
            education = target_profile.get('education', [])
            for edu in education:
                if 'carnegie mellon' in edu.get('school', '').lower():
                    return 'cmu_alumni'
            
            # Check for research background
            if target_profile.get('papers') or 'research' in target_profile.get('position', '').lower():
                return 'research_focused'
            
            # Check for mutual connections
            if context.get('mutual_connection_name'):
                return 'mutual_connection'
            
            # Check if met at conference
            if context.get('conference_name'):
                return 'conference_meeting'
            
            # Default to company focused
            return 'company_focused'
        
        elif message_type == MessageType.INITIAL_MESSAGE:
            if context.get('purpose') == 'collaboration':
                return 'collaboration_inquiry'
            elif context.get('purpose') == 'information':
                return 'information_seeking'
            else:
                return 'research_discussion'
        
        elif message_type == MessageType.MEETING_REQUEST:
            if context.get('meeting_type') == 'coffee':
                return 'coffee_chat'
            elif context.get('meeting_type') == 'conference':
                return 'conference_meeting'
            else:
                return 'video_call'
        
        # Default to first available variant
        variants = self.get_available_variants(message_type)
        return variants[0] if variants else 'default'