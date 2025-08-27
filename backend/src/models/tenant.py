from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class BillingPlan(db.Model):
    __tablename__ = 'billing_plans'
    
    plan_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    price_per_month = db.Column(db.Numeric(10, 2), nullable=False)
    data_limit_gb = db.Column(db.Integer, nullable=False)
    user_limit = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<BillingPlan {self.name}>'
    
    def to_dict(self):
        return {
            'plan_id': self.plan_id,
            'name': self.name,
            'description': self.description,
            'price_per_month': float(self.price_per_month) if self.price_per_month else None,
            'data_limit_gb': self.data_limit_gb,
            'user_limit': self.user_limit,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Tenant(db.Model):
    __tablename__ = 'tenants'
    
    tenant_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), nullable=False, unique=True)
    status = db.Column(db.String(50), nullable=False, default='active')
    billing_plan_id = db.Column(db.Integer, nullable=True)  # Remove foreign key constraint for now
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Tenant {self.name}>'
    
    def to_dict(self):
        return {
            'tenant_id': self.tenant_id,
            'name': self.name,
            'slug': self.slug,
            'status': self.status,
            'billing_plan_id': self.billing_plan_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ApiKey(db.Model):
    __tablename__ = 'api_keys'
    
    key_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = db.Column(db.String(36), nullable=False)  # Remove foreign key constraint for now
    key_name = db.Column(db.String(255), nullable=False)
    api_key = db.Column(db.String(255), nullable=False, unique=True)
    permissions = db.Column(db.Text)  # JSON string of permissions
    status = db.Column(db.String(50), nullable=False, default='active')
    last_used_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<ApiKey {self.key_name}>'
    
    def to_dict(self):
        return {
            'key_id': self.key_id,
            'tenant_id': self.tenant_id,
            'key_name': self.key_name,
            'api_key': self.api_key,
            'permissions': self.permissions,
            'status': self.status,
            'last_used_at': self.last_used_at.isoformat() if self.last_used_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }

