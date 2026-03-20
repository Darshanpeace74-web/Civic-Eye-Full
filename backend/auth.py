"""
Civic Eye - Authentication Routes
==================================
Handles citizen registration, login, and admin authentication.
Uses JWT tokens for session management.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from models import db, User, Admin
from datetime import datetime

auth_bp = Blueprint('auth', __name__)


# ============================================================================
# CITIZEN AUTHENTICATION
# ============================================================================

@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    """
    Register a new citizen user.
    
    Request Body:
    {
        "email": "user@example.com",
        "password": "securepassword",
        "full_name": "John Doe",
        "phone": "9876543210",
        "gov_id": "123456789012"  // Will be masked for storage
    }
    
    Response:
    {
        "message": "Registration successful",
        "user": {...}
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'full_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if email already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create new user
        user = User(
            email=data['email'],
            full_name=data['full_name'],
            phone=data.get('phone', '')
        )
        
        # Hash and store password
        user.set_password(data['password'])
        
        # Mask government ID (store only last 4 digits for display)
        # Example: "123456789012" -> "XXXX-XXXX-9012"
        gov_id = data.get('gov_id', '')
        if gov_id and len(gov_id) >= 4:
            user.gov_id_masked = f"XXXX-XXXX-{gov_id[-4:]}"
        
        # Save to database
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'Registration successful',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """
    Authenticate citizen and return JWT token.
    
    Request Body:
    {
        "email": "user@example.com",
        "password": "securepassword"
    }
    
    Response:
    {
        "message": "Login successful",
        "token": "jwt_token_here",
        "user": {...}
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        # Verify credentials
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate JWT token
        # Identity is user_id as string, type goes in additional_claims
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'type': 'citizen'}
        )
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    Get current authenticated user's details.
    Requires valid JWT token in Authorization header.
    """
    try:
        user_id = get_jwt_identity()  # Now returns the user ID as string
        claims = get_jwt()
        
        if claims.get('type') != 'citizen':
            return jsonify({'error': 'Invalid token type'}), 403
        
        user = User.query.get(int(user_id))
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# ADMIN AUTHENTICATION
# ============================================================================

@auth_bp.route('/api/admin/login', methods=['POST'])
def admin_login():
    """
    Authenticate administrator.
    
    Request Body:
    {
        "username": "admin",
        "password": "adminpassword"
    }
    
    Response:
    {
        "message": "Login successful",
        "token": "jwt_token_here",
        "admin": {...}
    }
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password are required'}), 400
        
        # Find admin by username
        admin = Admin.query.filter_by(username=data['username']).first()
        
        # Verify credentials
        if not admin or not admin.check_password(data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Generate JWT token with admin type
        access_token = create_access_token(
            identity=str(admin.id),
            additional_claims={'type': 'admin'}
        )
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'admin': admin.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/admin/me', methods=['GET'])
@jwt_required()
def get_current_admin():
    """
    Get current authenticated admin's details.
    """
    try:
        admin_id = get_jwt_identity()  # Now returns the admin ID as string
        claims = get_jwt()
        
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        admin = Admin.query.get(int(admin_id))
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        return jsonify({'admin': admin.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# LABOUR AUTHENTICATION (Phase 3)
# ============================================================================

@auth_bp.route('/api/auth/labour/login', methods=['POST'])
def labour_login():
    """
    Authenticate field worker (Labour).
    For hackathon demo, we allow login by email without password
    if the worker exists in the database.
    """
    try:
        data = request.get_json()
        email = data.get('email')
        
        if not email:
            return jsonify({'error': 'Email is required'}), 400
            
        from models import Labour
        labour = Labour.query.filter_by(email=email).first()
        
        if not labour:
            return jsonify({'error': 'Field worker not found with this email'}), 404
            
        if not labour.is_active:
            return jsonify({'error': 'Worker account is inactive'}), 403
            
        # Generate JWT token with labour type
        access_token = create_access_token(
            identity=str(labour.id),
            additional_claims={'type': 'labour'}
        )
        
        return jsonify({
            'message': 'Login successful',
            'token': access_token,
            'labour': labour.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

