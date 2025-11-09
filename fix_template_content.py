#!/usr/bin/env python3
"""
Fix the 'treat' template to have proper HTML content with bullets
"""
import sys
sys.path.insert(0, '/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation')

from app.core.database import get_db
from app.models.email_template import EmailTemplate

def fix_treat_template():
    db = next(get_db())
    
    # Find the 'treat' template
    template = db.query(EmailTemplate).filter(EmailTemplate.name == 'treat').first()
    
    if not template:
        print("❌ Template 'treat' not found!")
        return
    
    print(f"✅ Found template: {template.name} (ID: {template.id})")
    print(f"\n📊 Current Content:")
    print(f"HTML Content: {repr(template.html_content)}")
    print(f"Text Content: {repr(template.text_content)}")
    print(f"Attachments: {template.attachments}")
    
    # Convert text content to proper HTML with bullets
    html_content = """<ul><li><p>weew</p></li><li><p>FD</p></li></ul>"""
    text_content = """weew
FD"""
    
    # Update the template
    template.html_content = html_content
    template.text_content = text_content
    
    try:
        db.commit()
        print(f"\n✅ Template updated successfully!")
        print(f"\n📊 New Content:")
        print(f"HTML Content: {repr(template.html_content)}")
        print(f"Text Content: {repr(template.text_content)}")
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error updating template: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    fix_treat_template()
