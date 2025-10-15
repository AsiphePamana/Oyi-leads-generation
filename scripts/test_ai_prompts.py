#!/usr/bin/env python3
"""
Test AI prompts interactively
Run: python scripts/test_ai_prompts.py
"""
import sys
import os
import asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.ai_service import ai_service
import json

async def test_email_generation():
    """Test email generation with sample lead data"""
    print("\n" + "="*60)
    print("🧪 TESTING EMAIL GENERATION")
    print("="*60)
    
    # Sample lead data
    lead_info = {
        "name": "John Smith",
        "company": "TechStart Solutions",
        "job_title": "CEO",
        "industry": "Technology",
        "location": "Cape Town, South Africa",
        "email": "john.smith@techstart.com"
    }
    
    print("\n📋 Lead Information:")
    print(json.dumps(lead_info, indent=2))
    
    print("\n🔄 Generating email with AI...")
    
    result = await ai_service.generate_email_content(
        lead_info=lead_info,
        campaign_type="cold_outreach",
        tone="professional",
        additional_context="We offer web design and digital marketing services"
    )
    
    if result.get("success"):
        print("\n✅ Email Generated Successfully!")
        print("\n" + "-"*60)
        print(f"📧 SUBJECT: {result.get('subject')}")
        print("-"*60)
        print(f"\n📝 TEXT CONTENT:\n{result.get('text_content')}")
        print("-"*60)
        print(f"\n🎨 HTML CONTENT:\n{result.get('html_content')}")
        print("-"*60)
        print(f"\n💡 SUGGESTIONS:")
        for suggestion in result.get('suggestions', []):
            print(f"   - {suggestion}")
        print(f"\n📊 Personalization Score: {result.get('personalization_score')}/100")
    else:
        print(f"\n❌ Error: {result.get('error')}")

async def test_response_analysis():
    """Test email response analysis"""
    print("\n" + "="*60)
    print("🧪 TESTING RESPONSE ANALYSIS")
    print("="*60)
    
    original_email = "Hi John, I noticed TechStart is doing great work. Would you be interested in discussing how we can help with your digital marketing?"
    
    response = "Hi! Yes, I'd be interested. Can you send me more information about your services and pricing?"
    
    print(f"\n📧 Original Email: {original_email}")
    print(f"\n💬 Response: {response}")
    
    print("\n🔄 Analyzing response...")
    
    result = await ai_service.analyze_email_response(
        email_content=original_email,
        response_content=response
    )
    
    if result.get("success"):
        print("\n✅ Analysis Complete!")
        print(f"\n😊 Sentiment: {result.get('sentiment')}")
        print(f"🎯 Intent: {result.get('intent')}")
        print(f"⚡ Urgency: {result.get('urgency')}")
        print(f"👉 Next Action: {result.get('next_action')}")
        print(f"\n📌 Key Points:")
        for point in result.get('key_points', []):
            print(f"   - {point}")
        print(f"\n📊 Confidence: {result.get('confidence_score')}/100")
    else:
        print(f"\n❌ Error: {result.get('error')}")

async def test_lead_scoring():
    """Test lead scoring"""
    print("\n" + "="*60)
    print("🧪 TESTING LEAD SCORING")
    print("="*60)
    
    lead_data = {
        "first_name": "Sarah",
        "last_name": "Johnson",
        "company": "Digital Innovations Ltd",
        "job_title": "Marketing Director",
        "industry": "E-commerce",
        "company_size": "50 employees",
        "location": "Johannesburg, South Africa",
        "email": "sarah.j@digitalinnovations.com"
    }
    
    interaction_history = [
        {"type": "email_opened", "date": "2025-10-10"},
        {"type": "link_clicked", "date": "2025-10-11"},
        {"type": "email_replied", "date": "2025-10-12", "sentiment": "positive"}
    ]
    
    print("\n📋 Lead Data:")
    print(json.dumps(lead_data, indent=2))
    print("\n📊 Interaction History:")
    print(json.dumps(interaction_history, indent=2))
    
    print("\n🔄 Calculating lead score...")
    
    result = await ai_service.calculate_lead_score(
        lead_data=lead_data,
        interaction_history=interaction_history
    )
    
    if result.get("success"):
        print("\n✅ Lead Score Calculated!")
        print(f"\n🎯 Score: {result.get('score')}/100")
        print(f"\n📊 Scoring Factors:")
        for factor in result.get('factors', []):
            print(f"   - {factor}")
        print(f"\n💡 Recommendations:")
        for rec in result.get('recommendations', []):
            print(f"   - {rec}")
        print(f"\n📈 Confidence: {result.get('confidence')}")
    else:
        print(f"\n❌ Error: {result.get('error')}")

async def test_connection():
    """Test AI service connection"""
    print("\n" + "="*60)
    print("🧪 TESTING AI SERVICE CONNECTION")
    print("="*60)
    
    result = ai_service.test_connection()
    
    if result.get("success"):
        print("\n✅ Connection Successful!")
        print(f"   Model: {result.get('model')}")
        print(f"   Response: {result.get('response')}")
    else:
        print(f"\n❌ Connection Failed: {result.get('error')}")

async def main():
    print("\n" + "="*60)
    print("🤖 AI PROMPTS TESTING TOOL")
    print("="*60)
    
    if not ai_service.is_available():
        print("\n❌ AI Service Not Available!")
        print("   Please configure OPENAI_API_KEY in .env file")
        print("\n   Get your API key from: https://platform.openai.com/api-keys")
        return
    
    print("\nChoose a test:")
    print("1. Test Email Generation")
    print("2. Test Response Analysis")
    print("3. Test Lead Scoring")
    print("4. Test AI Connection")
    print("5. Run All Tests")
    print("6. Exit")
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == '1':
        await test_email_generation()
    elif choice == '2':
        await test_response_analysis()
    elif choice == '3':
        await test_lead_scoring()
    elif choice == '4':
        await test_connection()
    elif choice == '5':
        await test_connection()
        await test_email_generation()
        await test_response_analysis()
        await test_lead_scoring()
    elif choice == '6':
        print("\n👋 Goodbye!")
        return
    else:
        print("\n❌ Invalid choice")
        return
    
    print("\n" + "="*60)
    print("✅ TESTING COMPLETE!")
    print("="*60)
    print("\n💡 To customize prompts, edit: app/services/ai_service.py")
    print("📖 See OPENAI_PROMPTS_GUIDE.md for detailed instructions")
    print("\n")

if __name__ == "__main__":
    asyncio.run(main())
