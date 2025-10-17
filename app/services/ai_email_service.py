"""
AI Email Generation Service
Uses OpenAI to generate personalized emails for leads
"""

import openai
from typing import Dict, List, Optional
from app.core.config import settings
import json


class AIEmailService:
    """Service for AI-powered email generation"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        if self.api_key:
            openai.api_key = self.api_key
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE
    
    def generate_cold_email(
        self,
        lead_data: Dict,
        campaign_goal: str = "introduce_service",
        tone: str = "professional",
        company_info: Optional[Dict] = None
    ) -> Dict:
        """
        Generate a personalized cold email for a lead
        
        Args:
            lead_data: Dictionary with lead information (company, name, industry, etc.)
            campaign_goal: Goal of the email (introduce_service, schedule_meeting, etc.)
            tone: Email tone (professional, casual, friendly)
            company_info: Information about sender's company
            
        Returns:
            Dictionary with subject, body, and metadata
        """
        
        if not self.api_key:
            return {
                "success": False,
                "error": "OpenAI API key not configured"
            }
        
        # Build context
        lead_context = self._build_lead_context(lead_data)
        company_context = self._build_company_context(company_info) if company_info else ""
        goal_instruction = self._get_goal_instruction(campaign_goal)
        tone_instruction = self._get_tone_instruction(tone)
        
        # Create prompt
        prompt = f"""You are an expert email copywriter. Write a personalized cold email based on the following information:

LEAD INFORMATION:
{lead_context}

{company_context}

EMAIL GOAL:
{goal_instruction}

TONE:
{tone_instruction}

REQUIREMENTS:
1. Keep the email concise (150-200 words)
2. Personalize based on the lead's company and industry
3. Include a clear call-to-action
4. Make it engaging and human
5. Avoid being too salesy
6. Use the recipient's name if available
7. Reference their company specifically

Generate the email in JSON format with the following structure:
{{
    "subject": "Email subject line (under 60 characters)",
    "body": "Email body with proper formatting",
    "call_to_action": "The main CTA",
    "personalization_notes": "Brief notes on personalization used"
}}
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert email copywriter specializing in B2B cold outreach."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Parse response
            content = response.choices[0].message.content.strip()
            
            # Try to extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            email_data = json.loads(content)
            
            return {
                "success": True,
                "subject": email_data.get("subject", ""),
                "body": email_data.get("body", ""),
                "call_to_action": email_data.get("call_to_action", ""),
                "personalization_notes": email_data.get("personalization_notes", ""),
                "tokens_used": response.usage.total_tokens,
                "model": self.model
            }
            
        except json.JSONDecodeError:
            # Fallback: parse as plain text
            return {
                "success": True,
                "subject": "Personalized Email",
                "body": content,
                "call_to_action": "",
                "personalization_notes": "AI-generated",
                "tokens_used": 0,
                "model": self.model
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_follow_up_email(
        self,
        lead_data: Dict,
        previous_email: str,
        days_since_last: int = 3,
        tone: str = "professional"
    ) -> Dict:
        """
        Generate a follow-up email
        
        Args:
            lead_data: Lead information
            previous_email: Content of previous email
            days_since_last: Days since last email
            tone: Email tone
            
        Returns:
            Dictionary with subject, body, and metadata
        """
        
        if not self.api_key:
            return {
                "success": False,
                "error": "OpenAI API key not configured"
            }
        
        lead_context = self._build_lead_context(lead_data)
        tone_instruction = self._get_tone_instruction(tone)
        
        prompt = f"""You are an expert email copywriter. Write a follow-up email based on the following:

LEAD INFORMATION:
{lead_context}

PREVIOUS EMAIL:
{previous_email}

CONTEXT:
- It has been {days_since_last} days since the last email
- The recipient has not responded yet
- This is a gentle follow-up, not pushy

TONE:
{tone_instruction}

REQUIREMENTS:
1. Keep it short (100-150 words)
2. Reference the previous email briefly
3. Add new value or insight
4. Include a simple call-to-action
5. Be respectful of their time
6. Don't sound desperate

Generate the email in JSON format:
{{
    "subject": "Follow-up subject line",
    "body": "Email body",
    "call_to_action": "The main CTA"
}}
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at writing effective follow-up emails."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            content = response.choices[0].message.content.strip()
            
            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            email_data = json.loads(content)
            
            return {
                "success": True,
                "subject": email_data.get("subject", ""),
                "body": email_data.get("body", ""),
                "call_to_action": email_data.get("call_to_action", ""),
                "tokens_used": response.usage.total_tokens,
                "model": self.model
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def analyze_email_response(
        self,
        email_content: str,
        original_email: str
    ) -> Dict:
        """
        Analyze a lead's email response using AI
        
        Args:
            email_content: The response email content
            original_email: The original email sent
            
        Returns:
            Dictionary with sentiment, intent, and suggested actions
        """
        
        if not self.api_key:
            return {
                "success": False,
                "error": "OpenAI API key not configured"
            }
        
        prompt = f"""Analyze this email response and provide insights:

ORIGINAL EMAIL:
{original_email}

RESPONSE:
{email_content}

Analyze and provide:
1. Sentiment (positive, neutral, negative)
2. Interest level (high, medium, low, not_interested)
3. Intent (wants_meeting, needs_info, not_now, objection, other)
4. Key points mentioned
5. Suggested next action
6. Urgency level (high, medium, low)

Respond in JSON format:
{{
    "sentiment": "positive|neutral|negative",
    "interest_level": "high|medium|low|not_interested",
    "intent": "wants_meeting|needs_info|not_now|objection|other",
    "key_points": ["point1", "point2"],
    "suggested_action": "What to do next",
    "urgency": "high|medium|low",
    "summary": "Brief summary of the response"
}}
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing email responses and sales communications."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3  # Lower temperature for analysis
            )
            
            content = response.choices[0].message.content.strip()
            
            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(content)
            
            return {
                "success": True,
                **analysis,
                "tokens_used": response.usage.total_tokens
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_email_variations(
        self,
        base_email: Dict,
        num_variations: int = 3
    ) -> List[Dict]:
        """
        Generate multiple variations of an email for A/B testing
        
        Args:
            base_email: Base email with subject and body
            num_variations: Number of variations to generate
            
        Returns:
            List of email variations
        """
        
        if not self.api_key:
            return []
        
        prompt = f"""Generate {num_variations} variations of this email for A/B testing:

ORIGINAL EMAIL:
Subject: {base_email.get('subject', '')}
Body: {base_email.get('body', '')}

Create {num_variations} variations that:
1. Keep the same core message
2. Use different subject lines
3. Vary the opening and structure
4. Test different CTAs
5. Maintain the same tone

Respond in JSON format:
{{
    "variations": [
        {{
            "subject": "Subject line",
            "body": "Email body",
            "variation_focus": "What's different about this version"
        }}
    ]
}}
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at email A/B testing and optimization."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.8  # Higher temperature for creativity
            )
            
            content = response.choices[0].message.content.strip()
            
            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            data = json.loads(content)
            
            return data.get("variations", [])
            
        except Exception as e:
            print(f"Error generating variations: {e}")
            return []
    
    def _build_lead_context(self, lead_data: Dict) -> str:
        """Build context string from lead data"""
        context_parts = []
        
        if lead_data.get("contact_name"):
            context_parts.append(f"Contact Name: {lead_data['contact_name']}")
        if lead_data.get("company"):
            context_parts.append(f"Company: {lead_data['company']}")
        if lead_data.get("industry"):
            context_parts.append(f"Industry: {lead_data['industry']}")
        if lead_data.get("website"):
            context_parts.append(f"Website: {lead_data['website']}")
        if lead_data.get("address"):
            context_parts.append(f"Location: {lead_data['address']}")
        
        return "\n".join(context_parts) if context_parts else "Limited information available"
    
    def _build_company_context(self, company_info: Dict) -> str:
        """Build context string from company info"""
        context_parts = ["YOUR COMPANY:"]
        
        if company_info.get("name"):
            context_parts.append(f"Company Name: {company_info['name']}")
        if company_info.get("description"):
            context_parts.append(f"What We Do: {company_info['description']}")
        if company_info.get("value_proposition"):
            context_parts.append(f"Value Proposition: {company_info['value_proposition']}")
        
        return "\n".join(context_parts)
    
    def _get_goal_instruction(self, goal: str) -> str:
        """Get instruction based on campaign goal"""
        goals = {
            "introduce_service": "Introduce your service/product and explain how it can help their business",
            "schedule_meeting": "Request a brief meeting or call to discuss their needs",
            "offer_demo": "Offer a free demo or trial of your product",
            "share_content": "Share valuable content or insights relevant to their industry",
            "request_referral": "Ask for a referral or introduction",
            "follow_up": "Follow up on previous communication"
        }
        return goals.get(goal, "Introduce your service and start a conversation")
    
    def _get_tone_instruction(self, tone: str) -> str:
        """Get instruction based on tone"""
        tones = {
            "professional": "Professional and business-like, but warm",
            "casual": "Casual and conversational, like talking to a colleague",
            "friendly": "Friendly and approachable, building rapport",
            "formal": "Formal and respectful, very professional",
            "enthusiastic": "Enthusiastic and energetic, showing excitement"
        }
        return tones.get(tone, "Professional and warm")


# Singleton instance
ai_email_service = AIEmailService()
