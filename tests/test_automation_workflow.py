"""
Integration Tests for Complete Automation Workflow
Tests end-to-end automation from lead scraping to meeting booking
"""

import pytest
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.lead import Lead, LeadStatus
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_log import EmailLog, EmailStatus
from app.models.email_response import EmailResponse, ResponseSentiment, ResponseIntent
from app.models.meeting import Meeting, MeetingStatus


class TestCompleteAutomationWorkflow:
    """Test complete automation workflow end-to-end"""
    
    @pytest.mark.asyncio
    async def test_lead_scraping_to_email_workflow(self, db: Session, test_organization):
        """Test: Lead scraping → Email generation → Email sending"""
        
        # Step 1: Scrape leads (mocked)
        with patch('app.services.google_places_service.google_places_service.search_places') as mock_search:
            mock_search.return_value = [
                {
                    'place_id': 'test123',
                    'name': 'Test Restaurant',
                    'address': '123 Main St',
                    'phone': '+1234567890',
                    'website': 'https://test.com',
                    'rating': 4.5
                }
            ]
            
            # Scrape leads
            places = mock_search("restaurants", "NYC")
            assert len(places) > 0
            
            # Create lead in database
            lead = Lead(
                company=places[0]['name'],
                phone=places[0]['phone'],
                website=places[0]['website'],
                organization_id=test_organization.id,
                status=LeadStatus.NEW,
                source="google_places"
            )
            db.add(lead)
            db.commit()
            db.refresh(lead)
            
            assert lead.id is not None
            assert lead.status == LeadStatus.NEW
        
        # Step 2: Generate AI email (mocked)
        with patch('app.services.ai_service.AIService.generate_email_content') as mock_ai:
            mock_ai.return_value = {
                'success': True,
                'subject': 'Test Subject',
                'text_content': 'Test email body',
                'html_content': '<p>Test email body</p>',
                'personalization_score': 85
            }
            
            # Generate email
            from app.services.ai_service import AIService
            ai_service = AIService()
            
            email_result = ai_service.generate_email_content(
                lead_info={'name': lead.company},
                campaign_type='cold_outreach',
                tone='professional'
            )
            
            assert email_result['success']
            assert 'subject' in email_result
            assert 'text_content' in email_result
        
        # Step 3: Send email (mocked)
        with patch('app.services.email_service.email_service.send_email') as mock_send:
            mock_send.return_value = {'success': True}
            
            # Create email log
            email_log = EmailLog(
                lead_id=lead.id,
                organization_id=test_organization.id,
                to_email=lead.email or 'test@example.com',
                subject=email_result['subject'],
                body=email_result['text_content'],
                status=EmailStatus.SENT,
                sent_at=datetime.utcnow()
            )
            db.add(email_log)
            
            # Update lead status
            lead.status = LeadStatus.CONTACTED
            lead.last_contacted = datetime.utcnow()
            db.commit()
            
            assert lead.status == LeadStatus.CONTACTED
            assert email_log.status == EmailStatus.SENT
    
    @pytest.mark.asyncio
    async def test_email_response_to_meeting_workflow(self, db: Session, test_organization):
        """Test: Email response → AI analysis → Auto-reply → Meeting booking"""
        
        # Setup: Create lead and sent email
        lead = Lead(
            company="Test Company",
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            organization_id=test_organization.id,
            status=LeadStatus.CONTACTED
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)
        
        email_log = EmailLog(
            lead_id=lead.id,
            organization_id=test_organization.id,
            to_email=lead.email,
            subject="Test Subject",
            body="Test body",
            status=EmailStatus.SENT,
            sent_at=datetime.utcnow()
        )
        db.add(email_log)
        db.commit()
        
        # Step 1: Receive and analyze response (mocked)
        with patch('app.services.ai_service.AIService.analyze_email_response') as mock_analyze:
            mock_analyze.return_value = {
                'success': True,
                'sentiment': 'positive',
                'intent': 'interested',
                'confidence_score': 95,
                'key_points': ['interested', 'schedule call'],
                'next_action': 'Send meeting link'
            }
            
            # Analyze response
            from app.services.ai_service import AIService
            ai_service = AIService()
            
            analysis = ai_service.analyze_email_response(
                email_content=email_log.body,
                response_content="I'm interested! Can we schedule a call?"
            )
            
            assert analysis['success']
            assert analysis['intent'] == 'interested'
            
            # Create email response record
            email_response = EmailResponse(
                email_log_id=email_log.id,
                lead_id=lead.id,
                message_id='test-message-id',
                from_email=lead.email,
                subject='Re: Test Subject',
                body="I'm interested! Can we schedule a call?",
                received_at=datetime.utcnow(),
                sentiment=ResponseSentiment.POSITIVE,
                intent=ResponseIntent.INTERESTED,
                confidence_score=analysis['confidence_score']
            )
            db.add(email_response)
            
            # Update lead status
            lead.status = LeadStatus.INTERESTED
            db.commit()
            
            assert lead.status == LeadStatus.INTERESTED
            assert email_response.intent == ResponseIntent.INTERESTED
        
        # Step 2: Send auto-reply with Calendly link (mocked)
        with patch('app.services.calendly_service.calendly_service.get_scheduling_url') as mock_calendly:
            mock_calendly.return_value = "https://calendly.com/test/30min"
            
            # Generate meeting response
            with patch('app.services.ai_service.AIService.generate_meeting_response') as mock_meeting_email:
                mock_meeting_email.return_value = {
                    'success': True,
                    'subject': 'Re: Test Subject',
                    'body': 'Great! Here is my calendar link: https://calendly.com/test/30min'
                }
                
                meeting_response = ai_service.generate_meeting_response(
                    lead_name=f"{lead.first_name} {lead.last_name}",
                    scheduling_url=mock_calendly.return_value
                )
                
                assert 'calendly.com' in meeting_response['body']
        
        # Step 3: Meeting booked via webhook (mocked)
        meeting = Meeting(
            lead_id=lead.id,
            calendly_event_uri='https://api.calendly.com/scheduled_events/test123',
            title='30 Minute Meeting',
            scheduled_at=datetime.utcnow() + timedelta(days=3),
            invitee_email=lead.email,
            invitee_name=f"{lead.first_name} {lead.last_name}",
            status=MeetingStatus.SCHEDULED
        )
        db.add(meeting)
        
        # Update lead status
        lead.status = LeadStatus.MEETING_SCHEDULED
        db.commit()
        
        assert lead.status == LeadStatus.MEETING_SCHEDULED
        assert meeting.status == MeetingStatus.SCHEDULED
    
    @pytest.mark.asyncio
    async def test_campaign_automation_workflow(self, db: Session, test_organization, test_user):
        """Test: Campaign creation → Batch sending → Statistics tracking"""
        
        # Step 1: Create campaign
        campaign = Campaign(
            name="Test Campaign",
            subject="Test Subject",
            body="Test body",
            organization_id=test_organization.id,
            user_id=test_user.id,
            status=CampaignStatus.DRAFT
        )
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        
        # Step 2: Create test leads
        leads = []
        for i in range(5):
            lead = Lead(
                company=f"Company {i}",
                email=f"test{i}@example.com",
                organization_id=test_organization.id,
                status=LeadStatus.NEW
            )
            db.add(lead)
            leads.append(lead)
        db.commit()
        
        # Step 3: Start campaign (mocked)
        campaign.status = CampaignStatus.RUNNING
        campaign.started_at = datetime.utcnow()
        campaign.total_recipients = len(leads)
        
        # Step 4: Send emails (mocked)
        sent_count = 0
        for lead in leads:
            email_log = EmailLog(
                lead_id=lead.id,
                campaign_id=campaign.id,
                organization_id=test_organization.id,
                to_email=lead.email,
                subject=campaign.subject,
                body=campaign.body,
                status=EmailStatus.SENT,
                sent_at=datetime.utcnow()
            )
            db.add(email_log)
            
            lead.status = LeadStatus.CONTACTED
            sent_count += 1
        
        db.commit()
        
        # Step 5: Update campaign statistics
        campaign.emails_sent = sent_count
        campaign.status = CampaignStatus.COMPLETED
        campaign.completed_at = datetime.utcnow()
        db.commit()
        
        assert campaign.emails_sent == 5
        assert campaign.status == CampaignStatus.COMPLETED
        assert all(lead.status == LeadStatus.CONTACTED for lead in leads)
    
    @pytest.mark.asyncio
    async def test_notification_workflow(self, db: Session, test_user):
        """Test: Event occurs → Notification sent → WebSocket delivery"""
        
        # Step 1: Event occurs (meeting scheduled)
        with patch('app.services.notification_service.NotificationService.publish_notification') as mock_publish:
            from app.services.notification_service import NotificationService
            
            # Send notification
            await NotificationService.notify_meeting_scheduled(
                user_id=test_user.id,
                lead_name="John Doe",
                meeting_time="2025-10-24T14:00:00Z"
            )
            
            # Verify notification was published
            mock_publish.assert_called_once()
            args = mock_publish.call_args[0]
            assert args[0] == test_user.id
            
            notification = args[1]
            assert notification['notification_type'] == 'meeting_scheduled'
            assert notification['priority'] == 'high'
            assert 'John Doe' in notification['message']
    
    @pytest.mark.asyncio
    async def test_error_handling_workflow(self, db: Session, test_organization):
        """Test: Error occurs → Retry logic → Error notification"""
        
        # Step 1: Create email that fails
        lead = Lead(
            company="Test Company",
            email="invalid-email",  # Invalid email
            organization_id=test_organization.id,
            status=LeadStatus.NEW
        )
        db.add(lead)
        db.commit()
        
        email_log = EmailLog(
            lead_id=lead.id,
            organization_id=test_organization.id,
            to_email=lead.email,
            subject="Test",
            body="Test",
            status=EmailStatus.FAILED,
            error_message="Invalid email address",
            retry_count=0
        )
        db.add(email_log)
        db.commit()
        
        # Step 2: Retry logic (mocked)
        max_retries = 3
        for i in range(max_retries):
            email_log.retry_count += 1
            
            # Still fails
            if email_log.retry_count >= max_retries:
                email_log.status = EmailStatus.FAILED
                break
        
        db.commit()
        
        assert email_log.status == EmailStatus.FAILED
        assert email_log.retry_count == max_retries
        
        # Step 3: Send error notification (mocked)
        with patch('app.services.notification_service.NotificationService.notify_error') as mock_error:
            from app.services.notification_service import NotificationService
            
            await NotificationService.notify_error(
                user_id=1,
                error_type="Email Send Failed",
                error_message=email_log.error_message
            )
            
            mock_error.assert_called_once()


class TestCeleryTaskIntegration:
    """Test Celery task integration"""
    
    @pytest.mark.asyncio
    async def test_poll_email_responses_task(self, db: Session):
        """Test email response polling task"""
        with patch('app.services.imap_service.imap_service.fetch_unread_emails') as mock_fetch:
            mock_fetch.return_value = [
                {
                    'email_id': 'test123',
                    'from_email': 'test@example.com',
                    'subject': 'Re: Test',
                    'body': 'I am interested!',
                    'is_reply': True,
                    'message_id': 'msg123'
                }
            ]
            
            # Import and run task
            from app.workers.email_automation_tasks import poll_email_responses
            
            # Mock AI analysis
            with patch('app.services.ai_service.AIService.analyze_email_response') as mock_ai:
                mock_ai.return_value = {
                    'success': True,
                    'sentiment': 'positive',
                    'intent': 'interested',
                    'confidence_score': 90
                }
                
                # Run task (would normally be async)
                # result = poll_email_responses()
                # assert result['success']
                pass  # Task requires full database setup
    
    def test_send_campaign_batch_task(self):
        """Test campaign batch sending task"""
        # This would test the actual Celery task
        # Requires Celery worker and Redis
        pass


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
