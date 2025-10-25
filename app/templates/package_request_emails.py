"""
Email templates for package requests
HTML templates for professional-looking emails
"""

from typing import Optional
from app.core.config import settings

def user_acknowledgment_html(user_name: str, package_name: str, price: float, request_id: int, timestamp: str) -> str:
    """User acknowledgment email HTML"""
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
            <h1 style="color: white; margin: 0;">Package Request Received</h1>
        </div>
        
        <div style="padding: 30px; background: #f9fafb;">
            <p style="font-size: 16px;">Hello <strong>{user_name}</strong>,</p>
            <p>Thank you for requesting access to <strong>{package_name}</strong>!</p>
            
            <div style="background: white; border-left: 4px solid #667eea; padding: 20px; margin: 20px 0; border-radius: 4px;">
                <h3 style="margin-top: 0; color: #667eea;">Request Details</h3>
                <table style="width: 100%;">
                    <tr>
                        <td style="padding: 8px 0;"><strong>Package:</strong></td>
                        <td style="padding: 8px 0;">{package_name}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Price:</strong></td>
                        <td style="padding: 8px 0;">${price}/month</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Request ID:</strong></td>
                        <td style="padding: 8px 0;">#{request_id}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Submitted:</strong></td>
                        <td style="padding: 8px 0;">{timestamp}</td>
                    </tr>
                </table>
            </div>
            
            <div style="background: #e0e7ff; padding: 20px; border-radius: 4px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #4f46e5;">What Happens Next?</h3>
                <ol style="margin: 0; padding-left: 20px;">
                    <li style="margin: 8px 0;">Our admin team will review your request</li>
                    <li style="margin: 8px 0;">You'll receive an email once approved</li>
                    <li style="margin: 8px 0;">Your account will be activated immediately</li>
                </ol>
            </div>
            
            <p style="background: #fef3c7; padding: 15px; border-radius: 4px; border-left: 4px solid #f59e0b;">
                <strong>⏱️ Expected Response Time:</strong> Within 24-48 hours
            </p>
            
            <p>Questions? Contact us at <a href="mailto:{settings.SALES_CONTACT_EMAIL}" style="color: #667eea;">{settings.SALES_CONTACT_EMAIL}</a></p>
        </div>
        
        <div style="background: #1f2937; padding: 20px; text-align: center; color: #9ca3af;">
            <p style="margin: 0;">Best regards,<br><strong style="color: white;">Oyi Sales Team</strong></p>
        </div>
    </body>
    </html>
    """

def admin_notification_html(admin_name: str, user_name: str, user_email: str, company: str, 
                            package_name: str, price: float, request_id: int, timestamp: str,
                            approve_url: str, decline_url: str, dashboard_url: str) -> str:
    """Admin notification email HTML"""
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%); padding: 30px;">
            <h1 style="color: white; margin: 0;">⚠️ ACTION REQUIRED</h1>
            <p style="color: #fecaca; margin: 10px 0 0 0;">New Package Request</p>
        </div>
        
        <div style="padding: 30px; background: #f9fafb;">
            <p style="font-size: 16px;">Hello <strong>{admin_name}</strong>,</p>
            <p>A new package request requires your review:</p>
            
            <div style="background: #fef2f2; border-left: 4px solid #dc2626; padding: 20px; margin: 20px 0; border-radius: 4px;">
                <h3 style="margin-top: 0; color: #dc2626;">👤 User Details</h3>
                <table style="width: 100%;">
                    <tr>
                        <td style="padding: 8px 0; width: 120px;"><strong>Name:</strong></td>
                        <td style="padding: 8px 0;">{user_name}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Email:</strong></td>
                        <td style="padding: 8px 0;">{user_email}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Company:</strong></td>
                        <td style="padding: 8px 0;">{company}</td>
                    </tr>
                </table>
            </div>
            
            <div style="background: #eff6ff; border-left: 4px solid #3b82f6; padding: 20px; margin: 20px 0; border-radius: 4px;">
                <h3 style="margin-top: 0; color: #3b82f6;">📦 Package Details</h3>
                <table style="width: 100%;">
                    <tr>
                        <td style="padding: 8px 0; width: 120px;"><strong>Package:</strong></td>
                        <td style="padding: 8px 0;">{package_name}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0;"><strong>Price:</strong></td>
                        <td style="padding: 8px 0;">${price}/month</td>
                    </tr>
                </table>
            </div>
            
            <div style="background: white; padding: 20px; margin: 20px 0; border-radius: 4px; border: 1px solid #e5e7eb;">
                <h3 style="margin-top: 0;">📋 Request Info</h3>
                <p style="margin: 8px 0;"><strong>Request ID:</strong> #{request_id}</p>
                <p style="margin: 8px 0;"><strong>Submitted:</strong> {timestamp}</p>
            </div>
            
            <div style="margin: 30px 0; text-align: center;">
                <a href="{approve_url}" style="background: #10b981; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; display: inline-block; margin: 5px; font-weight: bold;">
                    ✓ Approve Package
                </a>
                <a href="{decline_url}" style="background: #ef4444; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; display: inline-block; margin: 5px; font-weight: bold;">
                    ✗ Decline Request
                </a>
            </div>
            
            <p style="text-align: center; margin: 20px 0;">
                Or <a href="{dashboard_url}" style="color: #667eea;">review in dashboard →</a>
            </p>
        </div>
        
        <div style="background: #1f2937; padding: 20px; text-align: center; color: #9ca3af; font-size: 12px;">
            <p style="margin: 0;">This email was sent from your configured SMTP</p>
            <p style="margin: 5px 0;">Oyi Lead Generation Platform</p>
        </div>
    </body>
    </html>
    """

def approval_confirmation_html(user_name: str, package_name: str, price: float, 
                               admin_name: str, admin_email: str, features: list) -> str:
    """Approval confirmation email HTML"""
    features_html = "".join([f"<li style='margin: 8px 0;'>✓ {feature}</li>" for feature in features])
    
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 40px; text-align: center;">
            <div style="font-size: 60px; margin-bottom: 10px;">🎉</div>
            <h1 style="color: white; margin: 0;">Request Approved!</h1>
        </div>
        
        <div style="padding: 30px; background: #f9fafb;">
            <p style="font-size: 16px;">Hello <strong>{user_name}</strong>,</p>
            <p style="font-size: 18px; color: #10b981;"><strong>Great news! Your package request has been approved.</strong></p>
            
            <div style="background: #d1fae5; border-left: 4px solid #10b981; padding: 20px; margin: 20px 0; border-radius: 4px;">
                <h3 style="margin-top: 0; color: #059669;">📦 Package Activated</h3>
                <p style="margin: 8px 0;"><strong>Package:</strong> {package_name}</p>
                <p style="margin: 8px 0;"><strong>Price:</strong> ${price}/month</p>
                <p style="margin: 8px 0;"><strong>Approved by:</strong> {admin_name}</p>
            </div>
            
            <div style="background: white; padding: 20px; margin: 20px 0; border-radius: 4px; border: 1px solid #e5e7eb;">
                <h3 style="margin-top: 0;">🎁 You Now Have Access To:</h3>
                <ul style="list-style: none; padding: 0; margin: 0;">
                    {features_html}
                </ul>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="http://localhost:3000/dashboard" style="background: #667eea; color: white; padding: 15px 40px; text-decoration: none; border-radius: 8px; display: inline-block; font-weight: bold; font-size: 16px;">
                    🚀 Access Dashboard
                </a>
            </div>
            
            <p style="background: #e0e7ff; padding: 15px; border-radius: 4px; text-align: center;">
                Questions? Reply to this email or contact <a href="mailto:{admin_email}" style="color: #667eea;">{admin_email}</a>
            </p>
        </div>
        
        <div style="background: #1f2937; padding: 20px; text-align: center; color: #9ca3af;">
            <p style="margin: 0;">Best regards,<br><strong style="color: white;">{admin_name}</strong></p>
        </div>
    </body>
    </html>
    """
