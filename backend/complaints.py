"""
Civic Eye - Complaint Routes
=============================
Handles complaint submission, retrieval, and status tracking for citizens.
Integrates with the AI Priority Engine for automatic prioritization.
"""

import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from werkzeug.utils import secure_filename
from models import db, Complaint, User
from priority_engine import calculate_priority
from email_service import send_complaint_received_email
from image_analyzer import analyze_complaint_image, detect_category_from_image, validate_image_authenticity
from datetime import datetime
import uuid

complaints_bp = Blueprint('complaints', __name__)


def allowed_file(filename):
    """Check if the file extension is allowed."""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def is_image_file(filename):
    """Check if the file is an image."""
    IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in IMAGE_EXTENSIONS


# ============================================================================
# IMAGE ANALYSIS ENDPOINT (for frontend pre-submission analysis)
# ============================================================================

@complaints_bp.route('/api/complaints/analyze-image', methods=['POST'])
@jwt_required()
def analyze_uploaded_image():
    """
    Analyze an uploaded image before complaint submission.
    
    This endpoint:
    1. Validates image authenticity (rejects AI-generated/fake images)
    2. Detects the issue category from the image
    3. Returns analysis results for the frontend
    
    Request (multipart/form-data):
    - file: image file (required)
    
    Response:
    {
        "is_valid": true/false,
        "rejection_reason": "string or null",
        "detected_category": "Drainage/Garbage/Road/etc",
        "category_confidence": "HIGH/MEDIUM/LOW",
        "category_description": "What was detected in the image",
        "priority_level": "HIGH/MEDIUM/LOW",
        "severity_score": 1-100
    }
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if not file or not file.filename:
            return jsonify({'error': 'No file selected'}), 400
        
        if not is_image_file(file.filename):
            return jsonify({'error': 'Please upload an image file (PNG, JPG, JPEG, GIF)'}), 400
        
        # Save file temporarily for analysis
        filename = secure_filename(file.filename)
        temp_filename = f"temp_{uuid.uuid4().hex}_{filename}"
        
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        temp_path = os.path.join(upload_folder, temp_filename)
        file.save(temp_path)
        
        try:
            # Perform full image analysis
            analysis = analyze_complaint_image(temp_path)
            
            # Clean up temp file
            os.remove(temp_path)
            
            # Return analysis results
            return jsonify({
                'is_valid': analysis.get('is_valid', True),
                'rejection_reason': analysis.get('rejection_reason'),
                'detected_category': analysis.get('detected_category', 'Other'),
                'category_confidence': analysis.get('category_confidence', 'LOW'),
                'category_description': analysis.get('category_description', ''),
                'priority_level': analysis.get('priority_level', 'MEDIUM'),
                'severity_score': analysis.get('severity_score', 50),
                'detected_issues': analysis.get('detected_issues', []),
                'safety_hazards': analysis.get('safety_hazards', []),
                'recommendation': analysis.get('recommendation', ''),
                'ai_analyzed': analysis.get('ai_analyzed', False)
            }), 200
            
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# COMPLAINT SUBMISSION
# ============================================================================

@complaints_bp.route('/api/complaints', methods=['POST'])
@jwt_required()
def submit_complaint():
    """
    Submit a new complaint with optional file upload.
    
    Request (multipart/form-data):
    - category: string (required) - e.g., "Drainage", "Road", "Garbage"
    - description: string (required) - Detailed description of the issue
    - location_type: string (required) - e.g., "Near Hospital", "Residential"
    - urgency: string (required) - "Low", "Medium", "High"
    - latitude: float (optional) - GPS latitude
    - longitude: float (optional) - GPS longitude
    - address: string (optional) - Text address
    - file: file (optional) - Image or document evidence
    
    Response:
    {
        "message": "Complaint submitted successfully",
        "complaint": {...},
        "priority": {...}
    }
    """
    try:
        user_id = get_jwt_identity()  # Returns user ID as string
        claims = get_jwt()
        
        # Verify user type
        if claims.get('type') != 'citizen':
            return jsonify({'error': 'Citizen access required'}), 403
        
        user = User.query.get(int(user_id))
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get form data (for multipart/form-data with file upload)
        category = request.form.get('category')
        description = request.form.get('description')
        location_type = request.form.get('location_type')
        urgency = request.form.get('urgency')  # Now optional - AI will determine if not provided
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        address = request.form.get('address', '')
        
        # Validate required fields (urgency is now OPTIONAL - AI determines from photo)
        if not all([category, description, location_type]):
            return jsonify({
                'error': 'Missing required fields: category, description, location_type'
            }), 400
        
        # Handle file upload
        file_path = None
        has_image = False
        
        if 'file' in request.files:
            file = request.files['file']
            if file and file.filename and allowed_file(file.filename):
                # Generate unique filename
                filename = secure_filename(file.filename)
                unique_filename = f"{uuid.uuid4().hex}_{filename}"
                
                # Ensure upload folder exists
                upload_folder = current_app.config['UPLOAD_FOLDER']
                os.makedirs(upload_folder, exist_ok=True)
                
                # Save file
                file_path = os.path.join(upload_folder, unique_filename)
                file.save(file_path)
                
                # Check if it's an image
                has_image = filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}
        
        # AI-POWERED IMAGE ANALYSIS (Ollama Vision AI analyzes the photo)
        ai_analysis = None
        if has_image and file_path:
            # Use Ollama Vision AI to analyze the uploaded photo
            ai_analysis = analyze_complaint_image(file_path, category, location_type)
            
            # CHECK FOR FAKE/AI-GENERATED IMAGES
            if not ai_analysis.get('is_valid', True):
                # Remove the uploaded file since it's rejected
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                return jsonify({
                    'error': 'Image validation failed',
                    'rejection_reason': ai_analysis.get('rejection_reason', 'This image appears to be fake or AI-generated'),
                    'is_valid': False
                }), 400
            
            print(f"🤖 AI Image Analysis: {ai_analysis.get('priority_level')} priority, {ai_analysis.get('severity_score')}% severity")
            print(f"   Detected Category: {ai_analysis.get('detected_category')}")
        
        # Determine urgency from AI analysis or use fallback rules
        if not urgency:
            if ai_analysis:
                # Use AI-determined priority
                ai_priority = ai_analysis.get('priority_level', 'MEDIUM')
                urgency = 'High' if ai_priority == 'HIGH' else ('Medium' if ai_priority == 'MEDIUM' else 'Low')
            else:
                # Fallback: Rule-based urgency detection
                high_priority_categories = ['Electricity', 'Drainage', 'Water']
                high_priority_locations = ['Near Hospital', 'Near School']
                
                if category in high_priority_categories and location_type in high_priority_locations:
                    urgency = 'High'  # Dangerous situation near sensitive area
                elif category in high_priority_categories:
                    urgency = 'Medium'  # Potentially serious issue
                else:
                    urgency = 'Low'
        
        # Calculate final priority score (combining AI and rule-based)
        priority_result = calculate_priority(
            category=category,
            location_type=location_type,
            urgency=urgency,
            has_image=has_image
        )
        
        # Enhance priority result with AI analysis if available
        if ai_analysis:
            priority_result['ai_analysis'] = {
                'detected_issues': ai_analysis.get('detected_issues', []),
                'safety_hazards': ai_analysis.get('safety_hazards', []),
                'recommendation': ai_analysis.get('recommendation', ''),
                'ai_analyzed': ai_analysis.get('ai_analyzed', False)
            }
        
        # Create complaint record
        complaint = Complaint(
            user_id=user.id,
            category=category,
            description=description,
            location_type=location_type,
            urgency=urgency,
            latitude=float(latitude) if latitude else None,
            longitude=float(longitude) if longitude else None,
            address=address,
            file_path=file_path,
            has_image=has_image,
            priority_score=priority_result['priority_score'],
            priority_level=priority_result['priority_level'],
            priority_confidence=priority_result['confidence'],
            status='Submitted'
        )
        
        db.session.add(complaint)
        db.session.commit()
        
        # Send confirmation email
        send_complaint_received_email(
            recipient_email=user.email,
            recipient_name=user.full_name,
            complaint_id=complaint.id,
            category=category,
            priority_level=priority_result['priority_level']
        )
        
        return jsonify({
            'message': 'Complaint submitted successfully',
            'complaint': complaint.to_dict(),
            'priority': {
                'level': priority_result['priority_level'],
                'score': priority_result['priority_score'],
                'confidence': priority_result['confidence'],
                'explanation': priority_result['explanation']
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================================================
# DUPLICATE COMPLAINT DETECTION (AI Feature)
# ============================================================================

@complaints_bp.route('/api/complaints/nearby', methods=['GET'])
@jwt_required()
def check_nearby_complaints():
    """
    AI Duplicate Detection: Check if similar complaints exist near a location.
    Uses Haversine formula to calculate distance between GPS coordinates.
    
    Query Parameters:
    - lat: float (required) - Latitude of the location
    - lng: float (required) - Longitude of the location
    - category: string (optional) - Filter by category for more accurate matching
    - radius: float (optional) - Search radius in km (default: 0.5km = 500m)
    
    Response:
    {
        "duplicates": [...],
        "count": 2,
        "message": "Found 2 similar complaints within 500m"
    }
    """
    try:
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        category = request.args.get('category', '')
        radius_km = request.args.get('radius', 0.5, type=float)
        
        if lat is None or lng is None:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        # Get all complaints with GPS coordinates (excluding resolved ones older than 7 days)
        from datetime import timedelta
        from math import radians, sin, cos, sqrt, atan2
        
        query = Complaint.query.filter(
            Complaint.latitude.isnot(None),
            Complaint.longitude.isnot(None),
            Complaint.status != 'Resolved'  # Only active complaints
        )
        
        # Filter by category if provided
        if category:
            query = query.filter(Complaint.category == category)
        
        complaints = query.order_by(Complaint.created_at.desc()).limit(100).all()
        
        # Haversine formula to calculate distance between two GPS points
        def haversine_distance(lat1, lon1, lat2, lon2):
            R = 6371  # Earth's radius in kilometers
            
            lat1_rad, lon1_rad = radians(lat1), radians(lon1)
            lat2_rad, lon2_rad = radians(lat2), radians(lon2)
            
            dlat = lat2_rad - lat1_rad
            dlon = lon2_rad - lon1_rad
            
            a = sin(dlat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon/2)**2
            c = 2 * atan2(sqrt(a), sqrt(1-a))
            
            return R * c  # Distance in km
        
        # Find complaints within the radius
        nearby = []
        for complaint in complaints:
            distance = haversine_distance(lat, lng, complaint.latitude, complaint.longitude)
            if distance <= radius_km:
                complaint_dict = complaint.to_dict()
                complaint_dict['distance_km'] = round(distance, 3)
                nearby.append(complaint_dict)
        
        # Sort by distance (closest first)
        nearby.sort(key=lambda x: x['distance_km'])
        
        return jsonify({
            'duplicates': nearby,
            'count': len(nearby),
            'message': f"Found {len(nearby)} similar complaint{'s' if len(nearby) != 1 else ''} within {int(radius_km * 1000)}m",
            'search_radius_km': radius_km
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# COMPLAINT RETRIEVAL (for Citizens)
# ============================================================================

@complaints_bp.route('/api/complaints', methods=['GET'])
@jwt_required()
def get_user_complaints():
    """
    Get all complaints submitted by the current user.
    
    Query Parameters:
    - status: string (optional) - Filter by status
    - category: string (optional) - Filter by category
    
    Response:
    {
        "complaints": [...],
        "total": 10
    }
    """
    try:
        user_id = get_jwt_identity()  # Returns user ID as string
        claims = get_jwt()
        
        if claims.get('type') != 'citizen':
            return jsonify({'error': 'Citizen access required'}), 403
        
        # Build query
        query = Complaint.query.filter_by(user_id=int(user_id))
        
        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)
        
        category = request.args.get('category')
        if category:
            query = query.filter_by(category=category)
        
        # Order by creation date (newest first)
        query = query.order_by(Complaint.created_at.desc())
        
        complaints = query.all()
        
        return jsonify({
            'complaints': [c.to_dict() for c in complaints],
            'total': len(complaints)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@complaints_bp.route('/api/complaints/<int:complaint_id>', methods=['GET'])
@jwt_required()
def get_complaint_details(complaint_id):
    """
    Get details of a specific complaint.
    Citizens can only view their own complaints.
    
    Response:
    {
        "complaint": {...},
        "status_timeline": [...]
    }
    """
    try:
        user_id = get_jwt_identity()  # Returns user ID as string
        claims = get_jwt()
        
        complaint = Complaint.query.get(complaint_id)
        
        if not complaint:
            return jsonify({'error': 'Complaint not found'}), 404
        
        # Citizens can only view their own complaints
        if claims.get('type') == 'citizen':
            if complaint.user_id != int(user_id):
                return jsonify({'error': 'Access denied'}), 403
        
        # Build status timeline
        timeline = build_status_timeline(complaint)
        
        return jsonify({
            'complaint': complaint.to_dict(),
            'status_timeline': timeline
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def build_status_timeline(complaint):
    """
    Build a timeline of complaint status changes.
    For demo purposes, we generate a simulated timeline.
    """
    timeline = [
        {
            'status': 'Submitted',
            'timestamp': complaint.created_at.isoformat(),
            'completed': True,
            'description': 'Complaint registered in the system'
        },
        {
            'status': 'Reviewed',
            'timestamp': None,
            'completed': complaint.status in ['Reviewed', 'In Progress', 'Resolved'],
            'description': 'Authority has reviewed your complaint'
        },
        {
            'status': 'In Progress',
            'timestamp': None,
            'completed': complaint.status in ['In Progress', 'Resolved'],
            'description': 'Work is underway to resolve the issue'
        },
        {
            'status': 'Resolved',
            'timestamp': complaint.resolved_at.isoformat() if complaint.resolved_at else None,
            'completed': complaint.status == 'Resolved',
            'description': 'Issue has been resolved'
        }
    ]
    return timeline
