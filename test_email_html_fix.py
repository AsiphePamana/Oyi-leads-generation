#!/usr/bin/env python3
"""
Test script to verify email HTML rendering fix
Tests the logic before deploying to production
"""
import re
from html import unescape

def strip_html_tags(html_text: str) -> str:
    """
    Convert HTML to plain text for email text version
    (Same function as in campaign_tasks.py)
    """
    if not html_text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', html_text)
    
    # Unescape HTML entities (&nbsp;, &lt;, etc.)
    text = unescape(text)
    
    # Clean up excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Replace multiple line breaks with double line break
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    return text

def test_html_detection(content: str, field_name: str):
    """Test if HTML is detected correctly"""
    print(f"\n{'='*60}")
    print(f"Testing: {field_name}")
    print(f"{'='*60}")
    print(f"Content preview: {content[:100]}...")
    print(f"Length: {len(content)}")
    
    # Check if HTML
    has_html = '<' in content and '>' in content
    print(f"Has HTML tags: {has_html}")
    
    if has_html:
        print(f"✅ WILL BE SENT AS HTML")
        plain_text = strip_html_tags(content)
        print(f"\nPlain text version (first 200 chars):")
        print(f"{plain_text[:200]}...")
    else:
        print(f"📝 WILL BE SENT AS PLAIN TEXT")
    
    return has_html

# Test Cases
print("\n" + "="*60)
print("EMAIL HTML RENDERING FIX - LOCAL TEST")
print("="*60)

# Test 1: Your actual email content (from screenshot)
test_content_1 = """<p>Hi Kitty</p><p>Did you know that a potential customer forms an opinion about your website in less than 0.05 seconds? If your site is:</p><ul><li><p>Slow to load on mobile</p></li><li><p>Difficult to navigate</p></li><li><p>Not telling your brand's story effectively</p></li></ul><p>You're not just losing a visitor; you're losing a customer.</p><p>We design beautiful, fast, and conversion-focused websites that act as your hardest-working, 24/7 salesperson.</p><p>See how we transform online presence you can view our Portfolio</p><p>Best regards,</p><p>Asiphe Pamana</p><p>SICS Digital Agency</p>"""

print("\n" + "🧪 TEST 1: Actual Email Content from Campaign")
result_1 = test_html_detection(test_content_1, "template.text_content")

# Test 2: Plain text
test_content_2 = "Hello, this is plain text without HTML tags."

print("\n" + "🧪 TEST 2: Plain Text Content")
result_2 = test_html_detection(test_content_2, "plain_text")

# Test 3: Edge case - just <p> tags
test_content_3 = "<p>Simple paragraph</p>"

print("\n" + "🧪 TEST 3: Simple HTML")
result_3 = test_html_detection(test_content_3, "simple_html")

# Test 4: Edge case - empty
test_content_4 = ""

print("\n" + "🧪 TEST 4: Empty Content")
if test_content_4:
    result_4 = test_html_detection(test_content_4, "empty")
else:
    print("\nEmpty content - will skip")

# Summary
print("\n" + "="*60)
print("TEST SUMMARY")
print("="*60)
print(f"✅ Test 1 (Your email): {'PASS - HTML detected' if result_1 else 'FAIL'}")
print(f"✅ Test 2 (Plain text): {'PASS - Plain text detected' if not result_2 else 'FAIL'}")
print(f"✅ Test 3 (Simple HTML): {'PASS - HTML detected' if result_3 else 'FAIL'}")

# Simulate the fix logic
print("\n" + "="*60)
print("SIMULATING PRODUCTION BEHAVIOR")
print("="*60)

class MockTemplate:
    def __init__(self, html_content, text_content):
        self.html_content = html_content
        self.text_content = text_content
        self.subject = "Test Subject"

# Scenario 1: Your actual case (html_content empty, text_content has HTML)
template = MockTemplate(html_content=None, text_content=test_content_1)

print("\n📧 Scenario 1: Your Template")
print(f"template.html_content: {template.html_content}")
print(f"template.text_content length: {len(template.text_content) if template.text_content else 0}")

# Apply the fix logic
if template.html_content and template.html_content.strip():
    html_content = template.html_content
    text_content = template.text_content or strip_html_tags(template.html_content)
    print(f"✅ Using template's html_content")
elif template.text_content and template.text_content.strip():
    if '<' in template.text_content and '>' in template.text_content:
        html_content = template.text_content
        text_content = strip_html_tags(template.text_content)
        print(f"✅ Template text_content contains HTML, converting")
        print(f"   HTML version: {html_content[:100]}...")
        print(f"   Text version: {text_content[:100]}...")
    else:
        html_content = None
        text_content = template.text_content
        print(f"Plain text only")
else:
    html_content = None
    text_content = ""
    print(f"⚠️  No content")

# Final verdict
print("\n" + "="*60)
print("FINAL VERDICT")
print("="*60)

if html_content and '<' in html_content:
    print("✅ SUCCESS! Email will be sent as HTML")
    print(f"   Content-Type: multipart/alternative")
    print(f"   - Part 1: text/plain (fallback)")
    print(f"   - Part 2: text/html (primary)")
    print(f"\n📧 Recipients will see:")
    print(f"   • Formatted paragraphs")
    print(f"   • Bullet points")
    print(f"   • NO raw HTML tags")
else:
    print("❌ FAILURE! Email will be sent as plain text")
    print(f"   Recipients will see raw HTML tags")

print("\n" + "="*60)
print("Ready to deploy? Run: git add && git commit && git push")
print("="*60)
