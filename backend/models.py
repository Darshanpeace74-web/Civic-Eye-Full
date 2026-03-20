"""
Civic Eye - Database Models
===========================
SQLAlchemy models for Users, Admins, Complaints, and Email Logs.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """
    Citizen user model.
    Stores registration info including masked government ID.
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    # Masked Government ID (prototype only - last 4 digits stored for display)
    gov_id_masked = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to complaints
    complaints = db.relationship('Complaint', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary for API responses."""
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'gov_id_masked': self.gov_id_masked,
            'created_at': self.created_at.isoformat()
        }


class Admin(db.Model):
    """
    Administrator model for government/authority users.
    """
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    department = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'department': self.department
        }


class Labour(db.Model):
    """
    Labour/Field Worker model.
    Workers who are assigned to fix civic issues.
    """
    __tablename__ = 'labours'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    department = db.Column(db.String(100), nullable=True)  # e.g., "Roads", "Drainage", "Electricity"
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to complaints
    assigned_complaints = db.relationship('Complaint', backref='labour', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'department': self.department,
            'is_active': self.is_active
        }


class Complaint(db.Model):
    """
    Complaint model storing all issue details.
    Includes AI priority score, status tracking, and work assignment.
    
    Status Flow: Pending → Assigned → Work Completed → Verified → Resolved
                                                    ↓
                                             Rework Required
    """
    __tablename__ = 'complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Issue Details
    category = db.Column(db.String(50), nullable=False)  # Drainage, Road, Garbage, Electricity
    description = db.Column(db.Text, nullable=False)
    location_type = db.Column(db.String(50), nullable=False)  # Near School, Hospital, Residential, Public Road
    urgency = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    
    # Location (GPS)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.String(255), nullable=True)
    
    # Evidence (Before Image)
    file_path = db.Column(db.String(255), nullable=True)
    has_image = db.Column(db.Boolean, default=False)
    
    # AI Priority Analysis
    priority_score = db.Column(db.Float, nullable=True)
    priority_level = db.Column(db.String(20), nullable=True)  # HIGH, MEDIUM, LOW
    priority_confidence = db.Column(db.Float, nullable=True)  # Percentage
    
    # Status Tracking
    # Statuses: Pending, Assigned, Work Completed, Verified, Resolved, Rework Required
    status = db.Column(db.String(30), default='Pending')
    
    # Admin Response
    admin_response = db.Column(db.Text, nullable=True)
    resolution_days = db.Column(db.Integer, nullable=True)
    assigned_admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=True)
    
    # ============================================================
    # PHASE 2: Labour Assignment Fields
    # ============================================================
    labour_id = db.Column(db.Integer, db.ForeignKey('labours.id'), nullable=True)
    labour_name = db.Column(db.String(100), nullable=True)  # Denormalized for quick access
    assigned_at = db.Column(db.DateTime, nullable=True)  # When work was assigned
    deadline = db.Column(db.DateTime, nullable=True)  # Work must be completed by this date
    
    # ============================================================
    # PHASE 3: Work Completion Fields
    # ============================================================
    after_image_path = db.Column(db.String(255), nullable=True)  # Photo after fix
    after_image_latitude = db.Column(db.Float, nullable=True)  # GPS of after image
    after_image_longitude = db.Column(db.Float, nullable=True)
    completion_notes = db.Column(db.Text, nullable=True)  # Notes from labour
    completed_at = db.Column(db.DateTime, nullable=True)  # When work was marked complete
    
    # ============================================================
    # PHASE 4: Verification Fields
    # ============================================================
    verified_at = db.Column(db.DateTime, nullable=True)
    verification_status = db.Column(db.String(20), nullable=True)  # Approved, Rejected
    rejection_reason = db.Column(db.Text, nullable=True)
    reassignment_count = db.Column(db.Integer, default=0)  # Track escalations
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    def is_overdue(self):
        """Check if the assigned work is past deadline."""
        if self.deadline and self.status == 'Assigned':
            return datetime.utcnow() > self.deadline
        return False
    
    def to_dict(self):
        """Convert complaint to dictionary for API responses."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.full_name if self.user else None,
            'user_email': self.user.email if self.user else None,
            'category': self.category,
            'description': self.description,
            'location_type': self.location_type,
            'urgency': self.urgency,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'file_path': self.file_path,
            'has_image': self.has_image,
            'priority_score': self.priority_score,
            'priority_level': self.priority_level,
            'priority_confidence': self.priority_confidence,
            'status': self.status,
            'admin_response': self.admin_response,
            'resolution_days': self.resolution_days,
            # Phase 2: Assignment info
            'labour_id': self.labour_id,
            'labour_name': self.labour_name,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'is_overdue': self.is_overdue(),
            # Phase 3: Completion info
            'after_image_path': self.after_image_path,
            'after_image_latitude': self.after_image_latitude,
            'after_image_longitude': self.after_image_longitude,
            'completion_notes': self.completion_notes,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            # Phase 4: Verification info
            'verified_at': self.verified_at.isoformat() if self.verified_at else None,
            'verification_status': self.verification_status,
            'rejection_reason': self.rejection_reason,
            'reassignment_count': self.reassignment_count,
            # Timestamps
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }


class EmailLog(db.Model):
    """
    Email log for tracking notifications sent to citizens.
    Used for hackathon demo to show email functionality.
    """
    __tablename__ = 'email_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=False)
    recipient_email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    body = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'complaint_id': self.complaint_id,
            'recipient_email': self.recipient_email,
            'subject': self.subject,
            'body': self.body,
            'sent_at': self.sent_at.isoformat()
        }
