"""
Civic Eye - Main Flask Application
===================================
Entry point for the backend server.
Initializes the app, database, and registers all routes.

To run the server:
    cd backend
    python app.py

The server will start at http://localhost:5000
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db, Admin
import os

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS for frontend communication
CORS(app, resources={
    r"/api/*": {
        "origins": "*",  # Allow all origins for hackathon demo
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)


# ============================================================================
# REGISTER BLUEPRINTS (Routes)
# ============================================================================

from auth import auth_bp
from complaints import complaints_bp
from admin import admin_bp
from labour import labour_bp

app.register_blueprint(auth_bp)
app.register_blueprint(complaints_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(labour_bp)


# ============================================================================
# STATIC FILE SERVING (for uploaded evidence)
# ============================================================================

@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files (images, documents)."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has expired', 'code': 'token_expired'}), 401


@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"⚠️ JWT Invalid Token Error: {error}")  # Debug
    return jsonify({'error': 'Invalid token', 'code': 'invalid_token', 'debug': str(error)}), 401


@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'error': 'Authorization required', 'code': 'authorization_required'}), 401


# ============================================================================
# HEALTH CHECK & INFO
# ============================================================================

@app.route('/')
def index():
    """API health check endpoint."""
    return jsonify({
        'name': 'Civic Eye API',
        'version': '1.0.0',
        'status': 'running',
        'description': 'AI-powered civic issue reporting and prioritization system'
    })


@app.route('/api/health')
def health():
    """Detailed health check."""
    return jsonify({
        'status': 'healthy',
        'database': 'connected',
        'version': '1.0.0'
    })


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_database():
    """
    Create all database tables and add a default admin user.
    This runs on first startup to set up the system.
    """
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        if not Admin.query.filter_by(username='admin').first():
            default_admin = Admin(
                username='admin',
                email='admin@civiceye.gov',
                department='Central Authority'
            )
            default_admin.set_password('admin123')  # Demo password
            db.session.add(default_admin)
            db.session.commit()
            print("✓ Default admin created (username: admin, password: admin123)")
        
        print("✓ Database initialized successfully")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Initialize database on startup
    init_database()
    
    print("\n" + "=" * 60)
    print("🏛️  CIVIC EYE - Backend Server")
    print("=" * 60)
    print("API running at: http://localhost:5000")
    print("Health check:   http://localhost:5000/api/health")
    print("\nDefault Admin Login:")
    print("  Username: admin")
    print("  Password: admin123")
    print("=" * 60 + "\n")
    
    # Run the development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
