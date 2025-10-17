from openai import OpenAI
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import re

from app.core.config import settings
from app.services.rate_limit_service import rate_limit_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered features using OpenAI"""
    
    def __init__(self):
        self.client = None
        self.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS
        self.temperature = settings.OPENAI_TEMPERATURE
        
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            logger.warning("OpenAI API key not configured. AI features will be disabled.")
    
    def is_available(self) -> bool:
        """Check if AI service is available"""
        return self.client is not None and bool(self.api_key)
    
    def check_rate_limit(self, user_id: int) -> Dict[str, Any]:
        """Check AI rate limits for a user"""
        if not self.is_available():
            return {"allowed": False, "reason": "AI service not available"}
        
        return rate_limit_service.check_rate_limit(
            f"ai_user_{user_id}",
            limit_per_minute=settings.AI_REQUESTS_PER_MINUTE,
            limit_per_hour=settings.AI_REQUESTS_PER_HOUR,
            limit_per_day=settings.AI_REQUESTS_PER_DAY
        )
    
    def generate_email_content(
        self,
        lead_info: Dict[str, Any],
        campaign_type: str = "cold_outreach",
        tone: str = "professional",
        additional_context: str = "",
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Generate AI-powered email content for a lead"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available. Please configure OpenAI API key."
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            # Prepare the prompt
            prompt = self._build_email_prompt(lead_info, campaign_type, tone, additional_context)
            
            # Generate content using OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert email marketing copywriter specializing in B2B lead generation. Generate professional, personalized, and effective email content."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            parsed_content = self._parse_email_content(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                "subject": parsed_content.get("subject", ""),
                "html_content": parsed_content.get("html_content", ""),
                "text_content": parsed_content.get("text_content", ""),
                "suggestions": parsed_content.get("suggestions", []),
                "personalization_score": parsed_content.get("personalization_score", 0)
            }
            
        except Exception as e:
            logger.error(f"Error generating email content: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to generate email content: {str(e)}"
            }
    
    def analyze_email_response(
        self,
        email_content: str,
        response_content: str,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Analyze email response using AI"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            prompt = f"""
            Analyze this email response and provide insights:
            
            Original Email: {email_content[:500]}...
            
            Response: {response_content}
            
            Please analyze and return a JSON with:
            1. sentiment: positive/neutral/negative
            2. intent: interested/not_interested/needs_more_info/meeting_request/objection
            3. urgency: high/medium/low
            4. next_action: suggested next step
            5. key_points: list of important points mentioned
            6. confidence_score: 0-100 confidence in analysis
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at analyzing email responses for sales and lead generation. Provide accurate, actionable insights."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            analysis = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **analysis
            }
            
        except Exception as e:
            logger.error(f"Error analyzing email response: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to analyze response: {str(e)}"
            }
    
    def calculate_lead_score(
        self,
        lead_data: Dict[str, Any],
        interaction_history: List[Dict[str, Any]] = None,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Calculate AI-powered lead score"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            prompt = f"""
            Calculate a lead score (0-100) based on this information:
            
            Lead Data: {json.dumps(lead_data, indent=2)}
            
            Interaction History: {json.dumps(interaction_history or [], indent=2)[:1000]}...
            
            Consider factors like:
            - Company size and industry
            - Job title and seniority
            - Engagement level
            - Response patterns
            - Fit with ideal customer profile
            
            Return JSON with:
            - score: 0-100
            - factors: list of scoring factors
            - recommendations: suggested actions
            - confidence: confidence in score
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at lead scoring and qualification. Provide accurate, data-driven scores."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            scoring = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **scoring
            }
            
        except Exception as e:
            logger.error(f"Error calculating lead score: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to calculate lead score: {str(e)}"
            }
    
    def optimize_campaign(
        self,
        campaign_data: Dict[str, Any],
        performance_metrics: Dict[str, Any],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get AI-powered campaign optimization suggestions"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            prompt = f"""
            Analyze this email campaign and suggest optimizations:
            
            Campaign Data: {json.dumps(campaign_data, indent=2)}
            
            Performance Metrics: {json.dumps(performance_metrics, indent=2)}
            
            Provide optimization suggestions for:
            - Subject lines
            - Email content
            - Send timing
            - Audience targeting
            - Follow-up strategy
            
            Return JSON with:
            - overall_score: campaign performance score 0-100
            - optimizations: list of specific suggestions
            - priority_actions: top 3 actions to take
            - expected_improvement: estimated improvement percentage
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert email marketing strategist. Provide actionable, data-driven optimization recommendations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1500,
                temperature=0.4
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            optimization = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **optimization
            }
            
        except Exception as e:
            logger.error(f"Error optimizing campaign: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to optimize campaign: {str(e)}"
            }
    
    def _build_email_prompt(
        self,
        lead_info: Dict[str, Any],
        campaign_type: str,
        tone: str,
        additional_context: str
    ) -> str:
        """Build prompt for email generation"""
        
        prompt = f"""
        Generate a personalized email for this lead:
        
        Lead Information:
        - Name: {lead_info.get('name', 'N/A')}
        - Company: {lead_info.get('company', 'N/A')}
        - Job Title: {lead_info.get('job_title', 'N/A')}
        - Industry: {lead_info.get('industry', 'N/A')}
        - Location: {lead_info.get('location', 'N/A')}
        - Email: {lead_info.get('email', 'N/A')}
        
        Campaign Type: {campaign_type}
        Tone: {tone}
        Additional Context: {additional_context}
        
        Requirements:
        1. Create a compelling subject line
        2. Write both HTML and plain text versions
        3. Personalize based on lead information
        4. Include a clear call-to-action
        5. Keep it concise and professional
        6. Add personalization variables where appropriate
        
        Format the response as:
        SUBJECT: [subject line]
        
        HTML_CONTENT:
        [html version]
        
        TEXT_CONTENT:
        [plain text version]
        
        SUGGESTIONS:
        - [suggestion 1]
        - [suggestion 2]
        
        PERSONALIZATION_SCORE: [0-100]
        """
        
        return prompt
    
    def _parse_email_content(self, content: str) -> Dict[str, Any]:
        """Parse AI-generated email content"""
        
        result = {
            "subject": "",
            "html_content": "",
            "text_content": "",
            "suggestions": [],
            "personalization_score": 0
        }
        
        try:
            # Extract subject
            subject_match = re.search(r'SUBJECT:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
            if subject_match:
                result["subject"] = subject_match.group(1).strip()
            
            # Extract HTML content
            html_match = re.search(r'HTML_CONTENT:\s*\n(.*?)(?=TEXT_CONTENT:|SUGGESTIONS:|$)', content, re.DOTALL | re.IGNORECASE)
            if html_match:
                result["html_content"] = html_match.group(1).strip()
            
            # Extract text content
            text_match = re.search(r'TEXT_CONTENT:\s*\n(.*?)(?=SUGGESTIONS:|PERSONALIZATION_SCORE:|$)', content, re.DOTALL | re.IGNORECASE)
            if text_match:
                result["text_content"] = text_match.group(1).strip()
            
            # Extract suggestions
            suggestions_match = re.search(r'SUGGESTIONS:\s*\n(.*?)(?=PERSONALIZATION_SCORE:|$)', content, re.DOTALL | re.IGNORECASE)
            if suggestions_match:
                suggestions_text = suggestions_match.group(1).strip()
                result["suggestions"] = [
                    line.strip('- ').strip() 
                    for line in suggestions_text.split('\n') 
                    if line.strip().startswith('-')
                ]
            
            # Extract personalization score
            score_match = re.search(r'PERSONALIZATION_SCORE:\s*(\d+)', content, re.IGNORECASE)
            if score_match:
                result["personalization_score"] = int(score_match.group(1))
            
        except Exception as e:
            logger.error(f"Error parsing email content: {str(e)}")
        
        return result
    
    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        """Parse JSON response from AI"""
        
        try:
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                # If no JSON found, try to parse the entire content
                return json.loads(content)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON response: {content}")
            return {}
    
    def enhance_lead_data(
        self,
        lead_data: Dict[str, Any],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Enhance scraped lead data using AI"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            prompt = f"""
            Enhance and validate this scraped lead data:
            
            Raw Data: {json.dumps(lead_data, indent=2)}
            
            Please:
            1. Validate the data quality and accuracy
            2. Enrich missing information where possible
            3. Standardize formats (phone, email, address)
            4. Identify the industry if not provided
            5. Estimate company size if possible
            6. Extract additional contact information
            
            Return JSON with:
            - enhanced_data: improved/enriched data
            - validation_score: 0-100 data quality score
            - quality_score: 0-100 overall lead quality
            - missing_fields: list of important missing fields
            - recommendations: suggestions for improvement
            - confidence: confidence in enhancements
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at data validation and enrichment for B2B lead generation. Provide accurate, helpful enhancements."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1500,
                temperature=0.3
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            enhancement = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **enhancement
            }
            
        except Exception as e:
            logger.error(f"Error enhancing lead data: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to enhance lead data: {str(e)}"
            }
    
    def classify_business_type(
        self,
        business_data: Dict[str, Any],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Classify business type and industry using AI"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        try:
            prompt = f"""
            Classify this business and determine its industry:
            
            Business Data: {json.dumps(business_data, indent=2)}
            
            Analyze and return JSON with:
            - primary_industry: main industry category
            - secondary_industries: additional industry categories
            - business_type: B2B, B2C, or B2B2C
            - company_size_estimate: startup, small, medium, large, enterprise
            - target_market: who they likely sell to
            - business_model: how they likely make money
            - lead_quality_score: 0-100 score for lead generation potential
            - confidence: confidence in classification
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert business analyst specializing in industry classification and business intelligence."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            classification = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **classification
            }
            
        except Exception as e:
            logger.error(f"Error classifying business: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to classify business: {str(e)}"
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test AI service connection"""
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not configured"
            }
        
        try:
            # Test with a simple request
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # Use cheaper model for testing
                messages=[
                    {
                        "role": "user",
                        "content": "Reply with 'OK' if you can hear me."
                    }
                ],
                max_tokens=10
            )
            
            return {
                "success": True,
                "message": "AI service connection successful",
                "model": self.model,
                "response": response.choices[0].message.content.strip()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"AI service connection failed: {str(e)}"
            }


    def generate_meeting_response(
        self,
        lead_name: str,
        scheduling_url: str,
        context: str = "",
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """
        Generate a response email with meeting scheduling link
        
        Args:
            lead_name: Name of the lead
            scheduling_url: Calendly scheduling URL
            context: Additional context about the conversation
            tone: Email tone (professional, friendly, casual)
        
        Returns:
            Dict with generated email response
        """
        
        if not self.is_available():
            # Return a simple template if AI not available
            return {
                "success": True,
                "subject": "Let's Schedule a Meeting",
                "body": f"""Hi {lead_name},

Thank you for your interest! I'd love to discuss this further with you.

Please use the link below to schedule a convenient time for us to meet:

{scheduling_url}

Looking forward to speaking with you!

Best regards"""
            }
        
        try:
            prompt = f"""
            Generate a professional email response to schedule a meeting.
            
            Lead name: {lead_name}
            Scheduling link: {scheduling_url}
            Context: {context}
            Tone: {tone}
            
            Requirements:
            1. Thank them for their interest
            2. Express enthusiasm about meeting
            3. Include the scheduling link naturally
            4. Keep it concise (3-4 sentences)
            5. Professional but warm tone
            
            Return ONLY the email body text, no subject line.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at writing professional, engaging email responses."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            body = response.choices[0].message.content.strip()
            
            return {
                "success": True,
                "subject": "Let's Schedule a Meeting",
                "body": body
            }
            
        except Exception as e:
            logger.error(f"Error generating meeting response: {str(e)}")
            # Fallback to template
            return {
                "success": True,
                "subject": "Let's Schedule a Meeting",
                "body": f"""Hi {lead_name},

Thank you for your interest! I'd love to discuss this further with you.

Please use the link below to schedule a convenient time:

{scheduling_url}

Looking forward to our conversation!

Best regards"""
            }


    def generate_follow_up_email(
        self,
        original_email: str,
        days_since_sent: int,
        lead_info: Dict[str, Any],
        follow_up_number: int = 1,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate AI-powered follow-up email
        
        Args:
            original_email: The original email content
            days_since_sent: Days since original email was sent
            lead_info: Lead information
            follow_up_number: Which follow-up this is (1, 2, etc.)
            user_id: User ID for rate limiting
        
        Returns:
            Dict with generated follow-up email
        """
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        # Check rate limits
        if user_id:
            rate_check = self.check_rate_limit(user_id)
            if not rate_check["allowed"]:
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {rate_check['reason']}"
                }
        
        try:
            prompt = f"""
            Generate a follow-up email for this situation:
            
            Original Email: {original_email[:500]}...
            
            Days Since Sent: {days_since_sent}
            Follow-up Number: {follow_up_number}
            
            Lead Information:
            - Name: {lead_info.get('name', 'N/A')}
            - Company: {lead_info.get('company', 'N/A')}
            - Job Title: {lead_info.get('job_title', 'N/A')}
            
            Requirements:
            1. Reference the original email naturally
            2. Add value (don't just say "following up")
            3. Include a different angle or benefit
            4. Keep it brief and respectful
            5. Include a clear call-to-action
            6. Acknowledge they might be busy
            
            Format the response as:
            SUBJECT: [subject line]
            
            HTML_CONTENT:
            [html version]
            
            TEXT_CONTENT:
            [plain text version]
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at writing effective follow-up emails that add value and don't feel pushy."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=0.7
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            parsed_content = self._parse_email_content(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                "subject": parsed_content.get("subject", ""),
                "html_content": parsed_content.get("html_content", ""),
                "text_content": parsed_content.get("text_content", "")
            }
            
        except Exception as e:
            logger.error(f"Error generating follow-up email: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to generate follow-up: {str(e)}"
            }
    
    def extract_meeting_time(
        self,
        email_content: str,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Extract meeting time from email response using NLP
        
        Args:
            email_content: Email content to analyze
            user_id: User ID for rate limiting
        
        Returns:
            Dict with extracted meeting details
        """
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        try:
            prompt = f"""
            Extract meeting time information from this email:
            
            Email: {email_content}
            
            Extract and return JSON with:
            - has_meeting_request: true/false
            - proposed_dates: list of proposed dates/times
            - timezone: timezone if mentioned
            - meeting_type: in-person, video, phone, or unspecified
            - urgency: high, medium, low
            - confidence: 0-100 confidence in extraction
            
            If no meeting time is mentioned, return has_meeting_request: false
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting meeting information from emails using natural language processing."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
                temperature=0.2
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            meeting_info = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **meeting_info
            }
            
        except Exception as e:
            logger.error(f"Error extracting meeting time: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to extract meeting time: {str(e)}"
            }
    
    def generate_subject_line_variations(
        self,
        original_subject: str,
        count: int = 5,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate variations of a subject line for A/B testing
        
        Args:
            original_subject: Original subject line
            count: Number of variations to generate
            user_id: User ID for rate limiting
        
        Returns:
            Dict with subject line variations
        """
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        try:
            prompt = f"""
            Generate {count} variations of this email subject line:
            
            Original: {original_subject}
            
            Create variations that:
            1. Test different approaches (question, statement, benefit, curiosity)
            2. Vary length (short, medium, longer)
            3. Use different emotional triggers
            4. Maintain professionalism
            5. Are optimized for open rates
            
            Return JSON with:
            - variations: list of {count} subject lines
            - strategies: list of strategies used for each
            - predicted_performance: estimated open rate for each (0-100)
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert email copywriter specializing in high-performing subject lines."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.8
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            variations = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **variations
            }
            
        except Exception as e:
            logger.error(f"Error generating subject line variations: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to generate variations: {str(e)}"
            }
    
    def detect_spam_risk(
        self,
        email_content: str,
        subject_line: str,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Analyze email for spam risk factors
        
        Args:
            email_content: Email body content
            subject_line: Email subject line
            user_id: User ID for rate limiting
        
        Returns:
            Dict with spam risk analysis
        """
        
        if not self.is_available():
            return {
                "success": False,
                "error": "AI service not available"
            }
        
        try:
            prompt = f"""
            Analyze this email for spam risk factors:
            
            Subject: {subject_line}
            
            Content: {email_content[:1000]}...
            
            Check for:
            - Spam trigger words
            - Excessive capitalization or punctuation
            - Suspicious links or formatting
            - Misleading content
            - Compliance issues (CAN-SPAM, GDPR)
            
            Return JSON with:
            - spam_score: 0-100 (0=safe, 100=high risk)
            - risk_factors: list of identified issues
            - recommendations: how to improve
            - compliance_issues: any legal/compliance problems
            - deliverability_score: estimated deliverability 0-100
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at email deliverability and spam detection."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            # Parse the response
            content = response.choices[0].message.content.strip()
            spam_analysis = self._parse_json_response(content)
            
            # Update rate limit
            if user_id:
                rate_limit_service.increment_usage(f"ai_user_{user_id}")
            
            return {
                "success": True,
                **spam_analysis
            }
            
        except Exception as e:
            logger.error(f"Error detecting spam risk: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to analyze spam risk: {str(e)}"
            }


# Create global instance
ai_service = AIService()
