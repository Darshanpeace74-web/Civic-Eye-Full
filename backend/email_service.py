"""
Civic Eye - Email Notification Service
=======================================
Mock SMTP service for hackathon demonstration.

In a production environment, this would connect to a real SMTP server
or email API (SendGrid, AWS SES, etc.). For the hackathon demo, we:
1. Log all emails to a file for verification
2. Store email records in the database
3. Print to console for live demo visibility

This approach lets judges see that email functionality works without
requiring actual email infrastructure.
"""

import os
from datetime import datetime
from config import Config


def send_status_update_email(
    recipient_email: str,
    recipient_name: str,
    complaint_id: int,
    old_status: str,
    new_status: str,
    admin_message: str = None,
    resolution_days: int = None
) -> dict:
    """
    Send email notification when complaint status is updated.
    
    Args:
        recipient_email: Citizen's email address
        recipient_name: Citizen's full name
        complaint_id: ID of the complaint
        old_status: Previous status
        new_status: Updated status
        admin_message: Optional message from admin
        resolution_days: Expected days to resolution
    
    Returns:
        Dictionary with email details and send status
    """
    
    # Build email subject
    subject = f"Civic Eye: Your Complaint #{complaint_id} Status Updated"
    
    # Build email body based on status
    body = f"""
Dear {recipient_name},

Your complaint (ID: #{complaint_id}) status has been updated.

Previous Status: {old_status}
New Status: {new_status}
"""
    
    # Add resolution timeline if provided
    if resolution_days:
        body += f"""
Expected Resolution: Within {resolution_days} days
"""
    
    # Add admin message if provided
    if admin_message:
        body += f"""
Message from Authority:
{admin_message}
"""
    
    # Add footer
    body += """
Thank you for using Civic Eye to report civic issues. Your participation helps improve our community.

Best regards,
Civic Eye Team
"""
    
    # Create email record
    email_record = {
        'recipient_email': recipient_email,
        'recipient_name': recipient_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    # Log to file (for demo verification)
    _log_email_to_file(email_record)
    
    # Print to console (for live demo)
    _print_email_to_console(email_record)
    
    return email_record


def send_complaint_received_email(
    recipient_email: str,
    recipient_name: str,
    complaint_id: int,
    category: str,
    priority_level: str
) -> dict:
    """
    Send confirmation email when a new complaint is submitted.
    """
    
    subject = f"Civic Eye: Complaint #{complaint_id} Received Successfully"
    
    body = f"""
Dear {recipient_name},

Thank you for reporting a civic issue through Civic Eye.

Your complaint has been registered with the following details:
- Complaint ID: #{complaint_id}
- Category: {category}
- AI Priority Level: {priority_level}

Current Status: Submitted

Our team will review your complaint and take appropriate action. You will receive email updates as the status changes.

Track your complaint status anytime at: [Civic Eye Portal]

Best regards,
Civic Eye Team
"""
    
    email_record = {
        'recipient_email': recipient_email,
        'recipient_name': recipient_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


def send_resolution_email(
    recipient_email: str,
    recipient_name: str,
    complaint_id: int,
    category: str,
    resolution_notes: str = None
) -> dict:
    """
    Send email when a complaint is marked as resolved.
    """
    
    subject = f"Civic Eye: Complaint #{complaint_id} Has Been Resolved"
    
    body = f"""
Dear {recipient_name},

Great news! Your complaint (ID: #{complaint_id}) regarding {category} has been resolved.

"""
    
    if resolution_notes:
        body += f"""Resolution Details:
{resolution_notes}

"""
    
    body += """We hope this resolves your concern. If you have any further issues, please don't hesitate to report them through Civic Eye.

Thank you for helping us improve our community!

Best regards,
Civic Eye Team
"""
    
    email_record = {
        'recipient_email': recipient_email,
        'recipient_name': recipient_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


# ============================================================================
# PHASE 2-4: WORK ASSIGNMENT & VERIFICATION EMAILS
# ============================================================================

def send_work_assigned_email(
    labour_email: str,
    labour_name: str,
    complaint_id: int,
    category: str,
    location: str,
    deadline_days: int
) -> dict:
    """
    Send email to labour when work is assigned to them.
    """
    
    subject = f"Civic Eye: New Work Assignment - Complaint #{complaint_id}"
    
    body = f"""
Dear {labour_name},

You have been assigned a new civic issue to resolve.

Assignment Details:
- Complaint ID: #{complaint_id}
- Category: {category}
- Location: {location}
- Deadline: {deadline_days} days from now

Please complete the work within the given deadline and upload a photo of the completed work through the Civic Eye portal.

Important: Failure to complete work within the deadline may result in reassignment and escalation.

Best regards,
Civic Eye Administration
"""
    
    email_record = {
        'recipient_email': labour_email,
        'recipient_name': labour_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


def send_work_completed_notification(
    citizen_email: str,
    citizen_name: str,
    complaint_id: int,
    category: str,
    labour_name: str
) -> dict:
    """
    Send email to citizen when work has been completed (pending verification).
    """
    
    subject = f"Civic Eye: Work Completed on Complaint #{complaint_id}"
    
    body = f"""
Dear {citizen_name},

Good news! The work on your complaint has been completed.

Complaint Details:
- Complaint ID: #{complaint_id}
- Category: {category}
- Completed By: {labour_name}

The work is now pending verification by our administration team. You will receive a final confirmation email once the work is verified.

Thank you for your patience.

Best regards,
Civic Eye Team
"""
    
    email_record = {
        'recipient_email': citizen_email,
        'recipient_name': citizen_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


def send_verification_email(
    citizen_email: str,
    citizen_name: str,
    complaint_id: int,
    category: str,
    is_approved: bool,
    notes: str = None
) -> dict:
    """
    Send final verification email to citizen - either approved (resolved) or rejected.
    """
    
    if is_approved:
        subject = f"Civic Eye: Complaint #{complaint_id} Successfully Resolved! ✓"
        
        body = f"""
Dear {citizen_name},

Great news! Your complaint (ID: #{complaint_id}) regarding {category} has been verified and marked as RESOLVED.

The work has been inspected and approved by our administration team.
"""
        if notes:
            body += f"""
Verification Notes:
{notes}
"""
        body += """
Thank you for using Civic Eye to report civic issues. Your participation helps improve our community!

If you have any further issues, please don't hesitate to report them.

Best regards,
Civic Eye Team
"""
    else:
        subject = f"Civic Eye: Update on Complaint #{complaint_id}"
        
        body = f"""
Dear {citizen_name},

We are writing regarding your complaint (ID: #{complaint_id}) about {category}.

Upon verification, we found that additional work is required. The issue has been flagged for rework and reassigned to our team.
"""
        if notes:
            body += f"""
Reason:
{notes}
"""
        body += """
We apologize for the inconvenience and will ensure the issue is properly resolved. You will receive another update once the work is completed.

Thank you for your patience.

Best regards,
Civic Eye Team
"""
    
    email_record = {
        'recipient_email': citizen_email,
        'recipient_name': citizen_name,
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


def send_deadline_warning_email(
    admin_email: str,
    complaint_id: int,
    category: str,
    labour_name: str,
    days_overdue: int
) -> dict:
    """
    Send warning email to admin when work is overdue.
    """
    
    subject = f"⚠️ Civic Eye: OVERDUE - Complaint #{complaint_id} Past Deadline"
    
    body = f"""
URGENT: Work Assignment Overdue

Complaint ID: #{complaint_id}
Category: {category}
Assigned To: {labour_name}
Days Overdue: {days_overdue}

Action Required:
- Review the assignment
- Contact the assigned worker
- Consider reassigning to another worker

Please take immediate action to resolve this escalation.

Civic Eye Administration System
"""
    
    email_record = {
        'recipient_email': admin_email,
        'recipient_name': 'Admin',
        'complaint_id': complaint_id,
        'subject': subject,
        'body': body.strip(),
        'sent_at': datetime.utcnow().isoformat(),
        'status': 'sent'
    }
    
    _log_email_to_file(email_record)
    _print_email_to_console(email_record)
    
    return email_record


# ============================================================================
# INTERNAL HELPER FUNCTIONS
# ============================================================================

def _log_email_to_file(email_record: dict):
    """
    Log email to a text file for verification during demo.
    """
    try:
        log_path = Config.MAIL_LOG_FILE
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write(f"SENT AT: {email_record['sent_at']}\n")
            f.write(f"TO: {email_record['recipient_email']}\n")
            f.write(f"SUBJECT: {email_record['subject']}\n")
            f.write("-" * 60 + "\n")
            f.write(email_record['body'] + "\n")
            f.write("=" * 60 + "\n\n")
    except Exception as e:
        print(f"[Email Log Error] Could not write to log file: {e}")


def _print_email_to_console(email_record: dict):
    """
    Print email to console for live demo visibility.
    """
    print("\n" + "=" * 60)
    print("📧 EMAIL NOTIFICATION SENT")
    print("=" * 60)
    print(f"To: {email_record['recipient_email']}")
    print(f"Subject: {email_record['subject']}")
    print("-" * 60)
    print(email_record['body'][:300] + "..." if len(email_record['body']) > 300 else email_record['body'])
    print("=" * 60 + "\n")


# ============================================================================
# DEMO / TESTING
# ============================================================================

if __name__ == '__main__':
    # Demo: Test email sending
    print("Testing Email Service...")
    
    # Test status update email
    send_status_update_email(
        recipient_email="citizen@example.com",
        recipient_name="John Doe",
        complaint_id=101,
        old_status="Submitted",
        new_status="In Progress",
        admin_message="We have assigned a team to address this issue.",
        resolution_days=3
    )
    
    print("\nEmail logged to:", Config.MAIL_LOG_FILE)
