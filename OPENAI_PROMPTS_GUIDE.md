# 🤖 OpenAI Prompts Customization Guide

## 📍 **Where to Write/Edit Prompts**

All OpenAI prompts are located in:
```
app/services/ai_service.py
```

---

## 🎯 **Available AI Features & Their Prompts**

### **1. Email Content Generation** (Lines 356-404)

**Location:** `_build_email_prompt()` method

**What it does:** Generates personalized cold outreach emails

**Current Prompt:**
```python
def _build_email_prompt(self, lead_info, campaign_type, tone, additional_context):
    prompt = f"""
    Generate a personalized email for this lead:
    
    Lead Information:
    - Name: {lead_info.get('name', 'N/A')}
    - Company: {lead_info.get('company', 'N/A')}
    - Job Title: {lead_info.get('job_title', 'N/A')}
    - Industry: {lead_info.get('industry', 'N/A')}
    
    Campaign Type: {campaign_type}
    Tone: {tone}
    
    Requirements:
    1. Create a compelling subject line
    2. Write both HTML and plain text versions
    3. Personalize based on lead information
    4. Include a clear call-to-action
    5. Keep it concise and professional
    """
```

**How to Customize:**
- Add your company's value proposition
- Specify your services (web design, digital marketing, etc.)
- Add industry-specific examples
- Customize the tone for SICS Digital Agency

**Example Customization:**
```python
prompt = f"""
Generate a personalized email for this lead:

Lead Information:
- Name: {lead_info.get('name', 'N/A')}
- Company: {lead_info.get('company', 'N/A')}
- Job Title: {lead_info.get('job_title', 'N/A')}
- Industry: {lead_info.get('industry', 'N/A')}

Campaign Type: {campaign_type}
Tone: {tone}

About SICS Digital Agency:
- We specialize in web design, digital marketing, and lead generation
- We help businesses grow their online presence
- We offer custom solutions tailored to each client's needs

Requirements:
1. Create a compelling subject line (max 60 characters)
2. Write both HTML and plain text versions
3. Highlight how SICS can solve their specific industry challenges
4. Include social proof or case study reference if relevant
5. Clear call-to-action: Book a free consultation
6. Keep email under 150 words
7. Use a friendly but professional tone
8. Add personalization based on their industry and role

Additional Context: {additional_context}
"""
```

---

### **2. Email Response Analysis** (Lines 142-156)

**Location:** `analyze_email_response()` method

**What it does:** Analyzes replies from leads to determine intent

**Current Prompt:**
```python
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
```

**How to Customize:**
- Add specific objection types relevant to your services
- Customize next_action suggestions for SICS workflow
- Add budget indicators
- Add decision-maker identification

---

### **3. Lead Scoring** (Lines 218-237)

**Location:** `calculate_lead_score()` method

**What it does:** Scores leads based on their data and engagement

**Current Prompt:**
```python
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
```

**How to Customize for SICS:**
```python
prompt = f"""
Calculate a lead score (0-100) for SICS Digital Agency:

Lead Data: {json.dumps(lead_data, indent=2)}
Interaction History: {json.dumps(interaction_history or [], indent=2)[:1000]}...

SICS Ideal Customer Profile:
- Industries: Technology, E-commerce, Professional Services, Healthcare
- Company Size: 10-500 employees (sweet spot: 20-100)
- Budget Range: R50,000 - R500,000 per project
- Decision Makers: CEO, Marketing Director, Business Owner
- Location: South Africa (Cape Town, Johannesburg, Durban preferred)

Scoring Criteria (weighted):
1. Industry Match (25 points)
   - High priority: Tech, E-commerce, Professional Services
   - Medium: Healthcare, Finance, Education
   - Low: Manufacturing, Retail

2. Company Size (20 points)
   - 20-100 employees: 20 points
   - 10-20 or 100-500: 15 points
   - <10 or >500: 10 points

3. Job Title/Seniority (20 points)
   - C-Level, Owner, Director: 20 points
   - Manager: 15 points
   - Other: 5 points

4. Engagement Level (20 points)
   - Opened email + clicked: 20 points
   - Opened email: 10 points
   - No engagement: 0 points

5. Location (10 points)
   - South Africa: 10 points
   - Other Africa: 5 points
   - International: 3 points

6. Budget Indicators (5 points)
   - Mentioned budget: 5 points
   - Asked about pricing: 3 points

Return JSON with:
- score: 0-100 (total score)
- breakdown: score per category
- factors: list of positive/negative factors
- recommendations: next steps based on score
- priority: high/medium/low
- confidence: confidence in score
"""
```

---

### **4. Campaign Optimization** (Lines 299-318)

**Location:** `optimize_campaign()` method

**What it does:** Analyzes campaign performance and suggests improvements

**How to Customize:**
- Add SICS-specific metrics
- Industry benchmarks
- A/B testing suggestions

---

### **5. Lead Data Enhancement** (Lines 491-511)

**Location:** `enhance_lead_data()` method

**What it does:** Enriches scraped lead data

**How to Customize:**
- Add South African business data sources
- Industry-specific validation rules
- SICS data quality standards

---

## 🛠️ **How to Edit Prompts**

### **Step 1: Open the file**
```bash
nano app/services/ai_service.py
# or use your IDE
```

### **Step 2: Find the method you want to customize**
- Email Generation: Line 356 (`_build_email_prompt`)
- Response Analysis: Line 142 (`analyze_email_response`)
- Lead Scoring: Line 218 (`calculate_lead_score`)
- Campaign Optimization: Line 299 (`optimize_campaign`)

### **Step 3: Edit the prompt string**
- Modify the `prompt = f"""..."""` section
- Add your specific requirements
- Include SICS branding and value props

### **Step 4: Save and restart backend**
```bash
pkill -f uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 💡 **Best Practices for Prompt Engineering**

### **1. Be Specific**
❌ Bad: "Generate an email"
✅ Good: "Generate a 100-word professional email for a B2B lead in the tech industry, highlighting our web design services"

### **2. Provide Context**
Always include:
- Who you are (SICS Digital Agency)
- What you offer
- Your ideal customer
- Desired outcome

### **3. Use Examples**
```python
prompt = f"""
Generate an email like this example:

Example Subject: "Quick question about [Company]'s digital presence"
Example Opening: "Hi [Name], I noticed [Company] is doing great work in [Industry]..."

Now generate for:
Lead: {lead_info}
"""
```

### **4. Specify Format**
```python
Return JSON with:
- subject: string (max 60 chars)
- body: string (max 150 words)
- cta: string (call to action)
```

### **5. Set Constraints**
- Word limits
- Tone requirements
- Required elements
- Forbidden words/phrases

---

## 🎨 **SICS-Specific Prompt Templates**

### **Template 1: Web Design Leads**
```python
f"""
Generate an email for a web design prospect:

Lead: {lead_info}

SICS Value Proposition:
- Modern, responsive websites
- SEO-optimized from day one
- Fast turnaround (4-6 weeks)
- Ongoing support included

Highlight:
1. Their current website issues (if known)
2. How a new website can increase their revenue
3. Our portfolio of similar projects
4. Free website audit offer

Tone: Professional but approachable
Length: 120-150 words
CTA: Book a free 30-minute consultation
"""
```

### **Template 2: Digital Marketing Leads**
```python
f"""
Generate an email for a digital marketing prospect:

Lead: {lead_info}

SICS Services:
- Google Ads management
- Social media marketing
- Content creation
- Lead generation campaigns

Focus on:
1. Their current marketing challenges
2. ROI-focused approach
3. Case study: [Industry] client got 300% ROI
4. Free marketing audit

Tone: Results-driven, confident
Length: 100-130 words
CTA: Download our free marketing guide
"""
```

---

## 🧪 **Testing Your Prompts**

### **Method 1: Direct API Test**
```python
# Create a test script
python scripts/test_ai_prompts.py
```

### **Method 2: Use the Dashboard**
1. Go to Email Campaigns
2. Click "Generate with AI"
3. Check the output
4. Iterate on the prompt

### **Method 3: API Endpoint**
```bash
curl -X POST http://localhost:8000/api/v1/ai/generate-email \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_info": {
      "name": "John Doe",
      "company": "TechCorp",
      "job_title": "CEO",
      "industry": "Technology"
    },
    "campaign_type": "cold_outreach",
    "tone": "professional"
  }'
```

---

## 📊 **Monitoring AI Performance**

Track these metrics:
- Email open rates (AI vs manual)
- Response rates
- Meeting booking rates
- Lead quality scores
- Cost per email generated

Adjust prompts based on performance!

---

## 🚀 **Quick Start: Customize for SICS Now**

1. **Open the file:**
   ```bash
   code app/services/ai_service.py
   ```

2. **Go to line 356** (`_build_email_prompt`)

3. **Replace with SICS-specific prompt** (see templates above)

4. **Save and restart backend**

5. **Test in dashboard** → Email Campaigns → Generate with AI

---

## 📞 **Need Help?**

- Check OpenAI docs: https://platform.openai.com/docs
- Prompt engineering guide: https://platform.openai.com/docs/guides/prompt-engineering
- Test prompts at: https://platform.openai.com/playground

---

**Happy Prompt Engineering! 🎉**
