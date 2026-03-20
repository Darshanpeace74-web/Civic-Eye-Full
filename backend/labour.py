"""
Civic Eye - Labour Routes
=========================
Phase 3: Handles labour/field worker functions for completing assigned work.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from models import db, Complaint, Labour
from email_service import send_work_completed_notification
from datetime import datetime
import os
import uuid

labour_bp = Blueprint('labour', __name__)

# Allowed file extensions for after-images
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ============================================================================
# PHASE 3: WORK COMPLETION
# ============================================================================

@labour_bp.route('/api/labour/my-assignments', methods=['GET'])
def get_labour_assignments():
    """
    Get all work assignments for a specific labour.
    
    Query Parameters:
    - labour_id: int - Labour ID to get assignments for
    - labour_name: string - Alternative: get by name
    - status: string - Filter by status (Assigned, Work Completed)
    """
    try:
        labour_id = request.args.get('labour_id', type=int)
        labour_name = request.args.get('labour_name')
        
        if not labour_id and not labour_name:
            return jsonify({'error': 'labour_id or labour_name is required'}), 400
        
        # Build query
        query = Complaint.query
        
        if labour_id:
            query = query.filter_by(labour_id=labour_id)
        elif labour_name:
            query = query.filter_by(labour_name=labour_name)
        
        # Filter by status if provided
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)
        else:
            # Default: show assigned and work completed
            query = query.filter(Complaint.status.in_(['Assigned', 'Work Completed', 'Rework Required']))
        
        complaints = query.order_by(Complaint.deadline.asc()).all()
        
        return jsonify({
            'assignments': [c.to_dict() for c in complaints],
            'total': len(complaints)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@labour_bp.route('/api/labour/complete-work', methods=['POST'])
def complete_work():
    """
    Phase 3: Mark work as completed with after-image upload.
    
    Request: multipart/form-data
    {
        "complaint_id": 123,
        "after_image": <file>,
        "latitude": 28.6139,      // GPS of completion location
        "longitude": 77.2090,
        "notes": "Fixed the pothole with new asphalt..."
    }
    
    Actions:
    1. Validates complaint is assigned
    2. Saves after-image to uploads/after/
    3. Updates complaint with completion data
    4. Changes status to "Work Completed"
    5. Notifies citizen that work is done (pending verification)
    """
    try:
        # Get form data
        complaint_id = request.form.get('complaint_id', type=int)
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        notes = request.form.get('notes', '')
        
        if not complaint_id:
            return jsonify({'error': 'complaint_id is required'}), 400
        
        # Get complaint
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # Validate status
        if complaint.status not in ['Assigned', 'Rework Required']:
            return jsonify({
                'error': f'Cannot complete. Status must be "Assigned" or "Rework Required", current is "{complaint.status}"'
            }), 400
        
        # Handle after-image upload
        after_image_path = None
        if 'after_image' in request.files:
            file = request.files['after_image']
            if file and file.filename and allowed_file(file.filename):
                # Create upload directory if not exists
                upload_folder = os.path.join(os.path.dirname(__file__), 'uploads', 'after')
                os.makedirs(upload_folder, exist_ok=True)
                
                # Generate unique filename
                ext = file.filename.rsplit('.', 1)[1].lower()
                unique_filename = f"after_{complaint_id}_{uuid.uuid4().hex[:8]}.{ext}"
                
                # Save file
                file_path = os.path.join(upload_folder, unique_filename)
                file.save(file_path)
                after_image_path = file_path
        
        # Update complaint with completion data
        complaint.after_image_path = after_image_path
        complaint.after_image_latitude = latitude
        complaint.after_image_longitude = longitude
        complaint.completion_notes = notes
        complaint.completed_at = datetime.utcnow()
        complaint.status = 'Work Completed'
        complaint.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Notify citizen that work is completed (pending verification)
        if complaint.user and complaint.user.email:
            send_work_completed_notification(
                citizen_email=complaint.user.email,
                citizen_name=complaint.user.full_name,
                complaint_id=complaint.id,
                category=complaint.category,
                labour_name=complaint.labour_name or 'Field Worker'
            )
        
        return jsonify({
            'message': 'Work marked as completed. Pending admin verification.',
            'complaint': complaint.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@labour_bp.route('/api/labour/complaint/<int:complaint_id>', methods=['GET'])
def get_complaint_details(complaint_id):
    """
    Get details of a specific complaint for labour view.
    """
    try:
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        return jsonify({
            'complaint': complaint.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
