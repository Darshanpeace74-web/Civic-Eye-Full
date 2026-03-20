"""
Civic Eye - Admin Routes
========================
Handles administrative functions: viewing, filtering, updating complaints,
work assignment, verification, and sending responses to citizens.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, Complaint, Admin, EmailLog, Labour
from email_service import (
    send_status_update_email, 
    send_resolution_email,
    send_work_assigned_email,
    send_verification_email,
    send_deadline_warning_email
)
from priority_engine import rank_complaints
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)


def require_admin():
    """Helper decorator to verify admin access."""
    admin_id = get_jwt_identity()  # Now returns admin ID as string
    claims = get_jwt()
    if claims.get('type') != 'admin':
        return None
    return Admin.query.get(int(admin_id))


# ============================================================================
# COMPLAINT MANAGEMENT
# ============================================================================

@admin_bp.route('/api/admin/complaints', methods=['GET'])
@jwt_required()
def get_all_complaints():
    """
    Get all complaints with filtering and sorting options.
    
    Query Parameters:
    - status: string - Filter by status (Submitted, Reviewed, In Progress, Resolved)
    - category: string - Filter by category
    - priority: string - Filter by priority level (HIGH, MEDIUM, LOW)
    - sort: string - Sort field (priority, date, status)
    - order: string - Sort order (asc, desc)
    - page: int - Page number for pagination
    - limit: int - Items per page
    
    Response:
    {
        "complaints": [...],
        "total": 100,
        "page": 1,
        "pages": 10,
        "stats": {
            "total": 100,
            "by_status": {...},
            "by_priority": {...}
        }
    }
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Build base query
        query = Complaint.query
        
        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)
        
        category = request.args.get('category')
        if category:
            query = query.filter_by(category=category)
        
        priority = request.args.get('priority')
        if priority:
            query = query.filter_by(priority_level=priority)
        
        # Get total before pagination
        total = query.count()
        
        # Sorting
        sort_field = request.args.get('sort', 'priority')
        sort_order = request.args.get('order', 'desc')
        
        if sort_field == 'priority':
            if sort_order == 'desc':
                query = query.order_by(Complaint.priority_score.desc())
            else:
                query = query.order_by(Complaint.priority_score.asc())
        elif sort_field == 'date':
            if sort_order == 'desc':
                query = query.order_by(Complaint.created_at.desc())
            else:
                query = query.order_by(Complaint.created_at.asc())
        elif sort_field == 'status':
            query = query.order_by(Complaint.status)
        else:
            # Default: sort by priority descending (most urgent first)
            query = query.order_by(Complaint.priority_score.desc())
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        paginated = query.paginate(page=page, per_page=limit, error_out=False)
        complaints = paginated.items
        
        # Calculate statistics for dashboard
        stats = calculate_stats()
        
        return jsonify({
            'complaints': [c.to_dict() for c in complaints],
            'total': total,
            'page': page,
            'pages': paginated.pages,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/complaints/<int:complaint_id>', methods=['GET'])
@jwt_required()
def get_complaint_details(complaint_id):
    """
    Get full details of a specific complaint for admin review.
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # Get email history for this complaint
        email_logs = EmailLog.query.filter_by(complaint_id=complaint_id).all()
        
        return jsonify({
            'complaint': complaint.to_dict(),
            'email_history': [e.to_dict() for e in email_logs]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/complaints/<int:complaint_id>', methods=['PUT'])
@jwt_required()
def update_complaint_status(complaint_id):
    """
    Update complaint status and optionally set resolution timeline.
    
    Request Body:
    {
        "status": "In Progress",  // Required: Submitted, Reviewed, In Progress, Resolved
        "resolution_days": 3,     // Optional: expected days to resolve
        "admin_response": "..."   // Optional: message to citizen
    }
    
    This will automatically send an email notification to the citizen.
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        data = request.get_json()
        
        # Validate status
        valid_statuses = ['Submitted', 'Reviewed', 'In Progress', 'Resolved']
        new_status = data.get('status')
        
        if new_status and new_status not in valid_statuses:
            return jsonify({
                'error': f'Invalid status. Must be one of: {valid_statuses}'
            }), 400
        
        # Store old status for email
        old_status = complaint.status
        
        # Update complaint
        if new_status:
            complaint.status = new_status
        
        if data.get('resolution_days'):
            complaint.resolution_days = data['resolution_days']
        
        if data.get('admin_response'):
            complaint.admin_response = data['admin_response']
        
        # Assign admin to complaint
        complaint.assigned_admin_id = admin.id
        complaint.updated_at = datetime.utcnow()
        
        # Set resolved timestamp if resolved
        if new_status == 'Resolved':
            complaint.resolved_at = datetime.utcnow()
        
        db.session.commit()
        
        # Send email notification
        email_record = None
        if new_status and new_status != old_status:
            if new_status == 'Resolved':
                email_result = send_resolution_email(
                    recipient_email=complaint.user.email,
                    recipient_name=complaint.user.full_name,
                    complaint_id=complaint.id,
                    category=complaint.category,
                    resolution_notes=data.get('admin_response')
                )
            else:
                email_result = send_status_update_email(
                    recipient_email=complaint.user.email,
                    recipient_name=complaint.user.full_name,
                    complaint_id=complaint.id,
                    old_status=old_status,
                    new_status=new_status,
                    admin_message=data.get('admin_response'),
                    resolution_days=data.get('resolution_days')
                )
            
            # Log email to database
            email_log = EmailLog(
                complaint_id=complaint.id,
                recipient_email=complaint.user.email,
                subject=email_result['subject'],
                body=email_result['body']
            )
            db.session.add(email_log)
            db.session.commit()
            email_record = email_log.to_dict()
        
        return jsonify({
            'message': 'Complaint updated successfully',
            'complaint': complaint.to_dict(),
            'email_sent': email_record
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/complaints/<int:complaint_id>/respond', methods=['POST'])
@jwt_required()
def add_admin_response(complaint_id):
    """
    Add or update admin response message for a complaint.
    
    Request Body:
    {
        "message": "We have dispatched a team...",
        "resolution_days": 5,
        "notify_citizen": true
    }
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        data = request.get_json()
        
        message = data.get('message')
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Update complaint
        complaint.admin_response = message
        complaint.assigned_admin_id = admin.id
        complaint.updated_at = datetime.utcnow()
        
        if data.get('resolution_days'):
            complaint.resolution_days = data['resolution_days']
        
        db.session.commit()
        
        # Send notification if requested
        email_record = None
        if data.get('notify_citizen', True):
            email_result = send_status_update_email(
                recipient_email=complaint.user.email,
                recipient_name=complaint.user.full_name,
                complaint_id=complaint.id,
                old_status=complaint.status,
                new_status=complaint.status,
                admin_message=message,
                resolution_days=data.get('resolution_days')
            )
            
            # Log email
            email_log = EmailLog(
                complaint_id=complaint.id,
                recipient_email=complaint.user.email,
                subject=email_result['subject'],
                body=email_result['body']
            )
            db.session.add(email_log)
            db.session.commit()
            email_record = email_log.to_dict()
        
        return jsonify({
            'message': 'Response added successfully',
            'complaint': complaint.to_dict(),
            'email_sent': email_record
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================================================
# DASHBOARD STATISTICS
# ============================================================================

def calculate_stats():
    """
    Calculate dashboard statistics for admin overview.
    """
    total = Complaint.query.count()
    
    # Count by status
    by_status = {
        'Submitted': Complaint.query.filter_by(status='Submitted').count(),
        'Reviewed': Complaint.query.filter_by(status='Reviewed').count(),
        'In Progress': Complaint.query.filter_by(status='In Progress').count(),
        'Resolved': Complaint.query.filter_by(status='Resolved').count()
    }
    
    # Count by priority
    by_priority = {
        'HIGH': Complaint.query.filter_by(priority_level='HIGH').count(),
        'MEDIUM': Complaint.query.filter_by(priority_level='MEDIUM').count(),
        'LOW': Complaint.query.filter_by(priority_level='LOW').count()
    }
    
    # Count by category
    categories = db.session.query(
        Complaint.category, db.func.count(Complaint.id)
    ).group_by(Complaint.category).all()
    
    by_category = {cat: count for cat, count in categories}
    
    return {
        'total': total,
        'by_status': by_status,
        'by_priority': by_priority,
        'by_category': by_category
    }


@admin_bp.route('/api/admin/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    """
    Get dashboard statistics for admin home page.
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        stats = calculate_stats()
        
        # Get recent activity (last 5 updated complaints)
        recent = Complaint.query.order_by(
            Complaint.updated_at.desc()
        ).limit(5).all()
        
        return jsonify({
            'stats': stats,
            'recent_activity': [c.to_dict() for c in recent]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# PHASE 2: LABOUR MANAGEMENT & WORK ASSIGNMENT
# ============================================================================

@admin_bp.route('/api/admin/labours', methods=['GET'])
@jwt_required()
def get_all_labours():
    """
    Get list of all available labours/field workers.
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        labours = Labour.query.filter_by(is_active=True).all()
        
        return jsonify({
            'labours': [l.to_dict() for l in labours],
            'total': len(labours)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/labours', methods=['POST'])
@jwt_required()
def create_labour():
    """
    Create a new labour/field worker.
    
    Request Body:
    {
        "name": "Ramesh Kumar",
        "phone": "9876543210",
        "email": "ramesh@example.com",
        "department": "Roads"
    }
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Name is required'}), 400
        
        labour = Labour(
            name=data['name'],
            phone=data.get('phone'),
            email=data.get('email'),
            department=data.get('department')
        )
        
        db.session.add(labour)
        db.session.commit()
        
        return jsonify({
            'message': 'Labour created successfully',
            'labour': labour.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/assign-labour', methods=['POST'])
@jwt_required()
def assign_labour():
    """
    Phase 2: Assign a labour to a complaint with deadline.
    
    Request Body:
    {
        "complaint_id": 123,
        "labour_id": 5,          // Optional if labour_name is provided
        "labour_name": "Ramesh", // Used if labour_id not provided
        "deadline_days": 3       // Days to complete work
    }
    
    Actions:
    1. Validates complaint status (must be Pending or Submitted)
    2. Assigns labour and sets deadline
    3. Updates status to "Assigned"
    4. Sends notification email to labour
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        complaint_id = data.get('complaint_id')
        if not complaint_id:
            return jsonify({'error': 'complaint_id is required'}), 400
        
        deadline_days = data.get('deadline_days', 3)  # Default 3 days
        
        # Get complaint
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # Validate status - can only assign pending/submitted complaints
        if complaint.status not in ['Pending', 'Submitted', 'Rework Required']:
            return jsonify({
                'error': f'Cannot assign work. Current status is "{complaint.status}". Must be Pending, Submitted, or Rework Required.'
            }), 400
        
        # Get or create labour
        labour = None
        labour_name = data.get('labour_name')
        labour_id = data.get('labour_id')
        
        if labour_id:
            labour = Labour.query.get(labour_id)
            if not labour:
                return jsonify({'error': 'Labour not found'}), 404
            labour_name = labour.name
        elif labour_name:
            # Find existing or create new labour
            labour = Labour.query.filter_by(name=labour_name).first()
            if not labour:
                labour = Labour(name=labour_name, department=complaint.category)
                db.session.add(labour)
                db.session.flush()
        else:
            return jsonify({'error': 'labour_id or labour_name is required'}), 400
        
        # Store old status
        old_status = complaint.status
        
        # Update complaint with assignment details
        complaint.labour_id = labour.id
        complaint.labour_name = labour_name
        complaint.assigned_at = datetime.utcnow()
        complaint.deadline = datetime.utcnow() + timedelta(days=deadline_days)
        complaint.resolution_days = deadline_days
        complaint.status = 'Assigned'
        complaint.assigned_admin_id = admin.id
        complaint.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Send email to labour (if email available)
        email_sent = None
        if labour.email:
            email_result = send_work_assigned_email(
                labour_email=labour.email,
                labour_name=labour.name,
                complaint_id=complaint.id,
                category=complaint.category,
                location=complaint.address or complaint.location_type,
                deadline_days=deadline_days
            )
            email_sent = email_result
        
        return jsonify({
            'message': f'Work assigned to {labour_name} successfully',
            'complaint': complaint.to_dict(),
            'labour': labour.to_dict(),
            'deadline': complaint.deadline.isoformat(),
            'email_sent': email_sent is not None
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/api/admin/overdue-complaints', methods=['GET'])
@jwt_required()
def get_overdue_complaints():
    """
    Get all complaints that are past their deadline.
    These need admin attention for reassignment.
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Find complaints that are assigned but past deadline
        overdue = Complaint.query.filter(
            Complaint.status == 'Assigned',
            Complaint.deadline < datetime.utcnow()
        ).all()
        
        overdue_list = []
        for c in overdue:
            data = c.to_dict()
            data['days_overdue'] = (datetime.utcnow() - c.deadline).days
            overdue_list.append(data)
        
        return jsonify({
            'overdue_complaints': overdue_list,
            'total': len(overdue_list)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# PHASE 4: WORK VERIFICATION
# ============================================================================

@admin_bp.route('/api/admin/verify-work', methods=['POST'])
@jwt_required()
def verify_work():
    """
    Phase 4: Verify completed work - approve or reject.
    
    Request Body:
    {
        "complaint_id": 123,
        "action": "approve" | "reject",
        "notes": "Work verified successfully" | "Poor quality, needs rework"
    }
    
    On APPROVE:
    - Status → "Resolved"
    - Send resolution email to citizen with before/after images
    
    On REJECT:
    - Status → "Rework Required"
    - Can be reassigned to same or different labour
    """
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        complaint_id = data.get('complaint_id')
        action = data.get('action')
        notes = data.get('notes', '')
        
        if not complaint_id:
            return jsonify({'error': 'complaint_id is required'}), 400
        
        if action not in ['approve', 'reject']:
            return jsonify({'error': 'action must be "approve" or "reject"'}), 400
        
        # Get complaint
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # Validate status
        if complaint.status != 'Work Completed':
            return jsonify({
                'error': f'Cannot verify. Status must be "Work Completed", current is "{complaint.status}"'
            }), 400
        
        old_status = complaint.status
        
        if action == 'approve':
            # Approve the work
            complaint.status = 'Resolved'
            complaint.verified_at = datetime.utcnow()
            complaint.resolved_at = datetime.utcnow()
            complaint.verification_status = 'Approved'
            complaint.admin_response = notes if notes else 'Work verified and approved.'
            
            # Send resolution email to citizen
            send_verification_email(
                citizen_email=complaint.user.email,
                citizen_name=complaint.user.full_name,
                complaint_id=complaint.id,
                category=complaint.category,
                is_approved=True,
                notes=notes
            )
            
            message = 'Work approved and complaint resolved'
            
        else:
            # Reject the work
            complaint.status = 'Rework Required'
            complaint.verification_status = 'Rejected'
            complaint.rejection_reason = notes if notes else 'Work quality not satisfactory.'
            complaint.reassignment_count += 1
            # Reset completion data
            complaint.completed_at = None
            
            # Send rejection email to citizen
            send_verification_email(
                citizen_email=complaint.user.email,
                citizen_name=complaint.user.full_name,
                complaint_id=complaint.id,
                category=complaint.category,
                is_approved=False,
                notes=notes
            )
            
            message = 'Work rejected. Complaint marked for rework.'
        
        complaint.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': message,
            'complaint': complaint.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

