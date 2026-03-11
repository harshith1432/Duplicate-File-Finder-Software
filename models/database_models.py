from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Users(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    scans = db.relationship('Scans', backref='user', lazy=True)

class Scans(db.Model):
    __tablename__ = 'scans'
    scan_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # allow anonymous scans for now
    scan_time = db.Column(db.DateTime, default=datetime.utcnow)
    total_files = db.Column(db.Integer, default=0)
    duplicates_found = db.Column(db.Integer, default=0)
    space_wasted = db.Column(db.BigInteger, default=0) # in bytes
    status = db.Column(db.String(50), default='started') # e.g., 'started', 'completed', 'failed'
    
    files = db.relationship('Files', backref='scan', lazy=True)
    duplicate_groups = db.relationship('DuplicateGroups', backref='scan', lazy=True)

class Files(db.Model):
    __tablename__ = 'files'
    file_id = db.Column(db.Integer, primary_key=True)
    file_path = db.Column(db.Text, nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False) # in bytes
    file_hash = db.Column(db.String(255), nullable=True) # MD5/SHA256, nullable for initial scan
    file_type = db.Column(db.String(50), nullable=True) # extension
    scan_id = db.Column(db.Integer, db.ForeignKey('scans.scan_id'), nullable=False)
    status = db.Column(db.String(50), default='active') # e.g., 'active', 'deleted', 'recycled'

class DuplicateGroups(db.Model):
    __tablename__ = 'duplicate_groups'
    group_id = db.Column(db.Integer, primary_key=True)
    file_hash = db.Column(db.String(255), nullable=False)
    scan_id = db.Column(db.Integer, db.ForeignKey('scans.scan_id'), nullable=False)
    
    # We could add relationships to files here, but it's easier to query files by hash and scan_id
