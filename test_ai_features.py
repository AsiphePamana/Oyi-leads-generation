#!/usr/bin/env python3
"""
Test script for AI features
Tests email generation, lead scoring, and response analysis
"""

import sys
from app.services.ai_service import AIService

# Initialize AI service
ai_service = AIService()

def test_ai_connection():
    """Test AI service connection"""
    print("\n" + "="*60)
    print("🔌 TESTING AI SERVICE CONNECTION")
    print("="*60)
    
    if not ai_service.is_available():
        print("❌ AI service is not available!")
        print("   Please check OPENAI_API_KEY in .env file")
        return False
    
    print("✅ AI service is available")
    print(f"   Model: {ai_service.model}")
    print(f"   Max tokens: {ai_service.max_tokens}")
    print(f"   Temperature: {ai_service.temperature}")
    
    # Test connection
    result = ai_service.test_connection()
    if result.get("success"):
        print("✅ OpenAI API connection successful")
        return True
    else:
        print(f"❌ Connection failed: {result.get('error')}")
        return False

def test_email_generation():
    """Test AI email generation"""
    print("\n" + "="*60)
    print("�� TESTING EMAIL GENERATION")
    print("="*60)
    
    # Sample lead data
    lead_info = {
        "first_name": "John",
        "last_name": "Smith",
        "email": "john@techstart.com",
        "company": "TechStart Solutions",
        "job_title": "CTO",
        "industry": "Technology",
        "estimated_value": 50000
    }
    
    print(f"\n📋 Lead Info:")
    print(f"   Name: {lead_info['first_name']} {lead_info['last_name']}")
    print(f"   Company: {lead_info['company']}")
    print(f"   Title: {lead_info['job_title']}")
    
    print("\n⏳ Generating email...")
    
    try:
        result = ai_service.generate_email_content(
            lead_info=lead_info,
            campaign_type="cold_outreach",
            tone="professional",
            additional_context="SICS Digital - Leading digital transformation agency"
        )
        
        if not result.get("success", True):
            print(f"\n❌ Email generation failed: {result.get('error')}")
            return False
        
        print("\n✅ Email Generated Successfully!")
        print("\n" + "-"*60)
        print(f"📌 Subject: {result.get('subject', 'N/A')}")
        print("-"*60)
        print(f"\n📝 Body:\n{result.get('body', 'N/A')[:500]}...")
        print("-"*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Email generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_lead_scoring():
    """Test AI lead scoring"""
    print("\n" + "="*60)
    print("🎯 TESTING LEAD SCORING")
    print("="*60)
    
    # Sample lead data
    lead_data = {
        "company": "TechStart Solutions",
        "job_title": "CTO",
        "industry": "Technology",
        "estimated_value": 50000,
        "lead_source": "Website",
        "status": "new"
    }
    
    print(f"\n📋 Lead Data:")
    for key, value in lead_data.items():
        print(f"   {key}: {value}")
    
    print("\n⏳ Calculating lead score...")
    
    try:
        result = ai_service.calculate_lead_score(lead_data)
        
        if not result.get("success", True):
            print(f"\n❌ Lead scoring failed: {result.get('error')}")
            return False
        
        print("\n✅ Lead Scored Successfully!")
        print("\n" + "-"*60)
        print(f"🎯 Score: {result.get('score', 0)}/100")
        print(f"🔥 Priority: {result.get('priority', 'N/A').upper()}")
        print("-"*60)
        print(f"\n📝 Recommendation:")
        print(f"   {result.get('recommendation', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Lead scoring failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_response_analysis():
    """Test AI response analysis"""
    print("\n" + "="*60)
    print("🔍 TESTING RESPONSE ANALYSIS")
    print("="*60)
    
    # Sample email response
    response_text = """Thanks for reaching out! I'm definitely interested in learning more about 
your digital transformation services. Would you be available for a call next week?"""
    
    original_email = "Hi John, I wanted to reach out about our digital transformation services..."
    
    print(f"\n📧 Response Text:")
    print(response_text)
    
    print("\n⏳ Analyzing response...")
    
    try:
        result = ai_service.analyze_email_response(
            email_content=original_email,
            response_content=response_text
        )
        
        if not result.get("success", True):
            print(f"\n❌ Response analysis failed: {result.get('error')}")
            return False
        
        print("\n✅ Response Analyzed Successfully!")
        print("\n" + "-"*60)
        print(f"😊 Sentiment: {result.get('sentiment', 'N/A').upper()}")
        print(f"🎯 Intent: {result.get('intent', 'N/A').upper()}")
        print("-"*60)
        
        if 'key_points' in result and result['key_points']:
            print(f"\n📝 Key Points:")
            for point in result['key_points']:
                print(f"   • {point}")
        
        print(f"\n💡 Suggested Action:")
        print(f"   {result.get('suggested_action', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Response analysis failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all AI feature tests"""
    print("\n" + "="*60)
    print("�� AI FEATURES TEST SUITE")
    print("="*60)
    
    results = {
        "connection": False,
        "email_generation": False,
        "lead_scoring": False,
        "response_analysis": False
    }
    
    # Test 1: Connection
    results["connection"] = test_ai_connection()
    if not results["connection"]:
        print("\n❌ AI service not available. Stopping tests.")
        return results
    
    # Test 2: Email Generation
    results["email_generation"] = test_email_generation()
    
    # Test 3: Lead Scoring
    results["lead_scoring"] = test_lead_scoring()
    
    # Test 4: Response Analysis
    results["response_analysis"] = test_response_analysis()
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, passed_test in results.items():
        status = "✅ PASSED" if passed_test else "❌ FAILED"
        print(f"{status} - {test_name.replace('_', ' ').title()}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! AI features are working perfectly!")
    elif passed > 0:
        print("\n⚠️ Some tests failed. Check the errors above.")
    else:
        print("\n❌ All tests failed. Please check your OpenAI API key configuration.")
    
    return results

if __name__ == "__main__":
    print("\n🚀 Starting AI Features Test...")
    
    try:
        results = run_all_tests()
        
        # Exit with appropriate code
        if all(results.values()):
            sys.exit(0)
        else:
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
