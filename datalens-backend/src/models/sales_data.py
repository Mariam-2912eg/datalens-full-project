from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

class SalesData(db.Model):
    __tablename__ = 'sales_data'
    
    record_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = db.Column(db.String(36), nullable=False)  # Remove foreign key constraint for now
    sale_date = db.Column(db.Date, nullable=False)
    product_id = db.Column(db.String(255))
    product_category = db.Column(db.String(255))
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    customer_id = db.Column(db.String(255))
    region = db.Column(db.String(255))
    source = db.Column(db.String(255))
    uploaded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SalesData {self.record_id}>'
    
    def to_dict(self):
        return {
            'record_id': self.record_id,
            'tenant_id': self.tenant_id,
            'sale_date': self.sale_date.isoformat() if self.sale_date else None,
            'product_id': self.product_id,
            'product_category': self.product_category,
            'quantity': self.quantity,
            'unit_price': float(self.unit_price) if self.unit_price else None,
            'total_price': float(self.total_price) if self.total_price else None,
            'customer_id': self.customer_id,
            'region': self.region,
            'source': self.source,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None
        }

class DailySalesSummary(db.Model):
    __tablename__ = 'daily_sales_summary'
    
    summary_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = db.Column(db.String(36), nullable=False)  # Remove foreign key constraint for now
    sale_date = db.Column(db.Date, nullable=False)
    product_category = db.Column(db.String(255))
    total_quantity_sold = db.Column(db.Integer, nullable=False, default=0)
    total_revenue = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<DailySalesSummary {self.summary_id}>'
    
    def to_dict(self):
        return {
            'summary_id': self.summary_id,
            'tenant_id': self.tenant_id,
            'sale_date': self.sale_date.isoformat() if self.sale_date else None,
            'product_category': self.product_category,
            'total_quantity_sold': self.total_quantity_sold,
            'total_revenue': float(self.total_revenue) if self.total_revenue else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

