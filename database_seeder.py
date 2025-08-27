#!/usr/bin/env python3
"""
Database Seeder for DataLens Platform
Seeds the Flask SQLite database with test data.
"""

import json
import sys
import os
from datetime import datetime

# Add the backend source directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'datalens-backend', 'src'))

from main import app
from models.user import db, User
from models.tenant import Tenant, BillingPlan, ApiKey
from models.sales_data import SalesData

def load_test_data():
    """Load test data from JSON files."""
    with open('test_tenants.json', 'r') as f:
        tenants_data = json.load(f)
    
    with open('test_users.json', 'r') as f:
        users_data = json.load(f)
    
    with open('test_sales_data.json', 'r') as f:
        sales_data = json.load(f)
    
    return tenants_data, users_data, sales_data

def seed_billing_plans():
    """Seed billing plans if they don't exist."""
    existing_plans = BillingPlan.query.count()
    if existing_plans > 0:
        print(f"Billing plans already exist ({existing_plans} plans)")
        return
    
    plans = [
        {
            "name": "Free",
            "description": "Free tier with basic features",
            "price_per_month": 0,
            "data_limit_gb": 1,
            "user_limit": 3
        },
        {
            "name": "Standard",
            "description": "Standard plan for growing businesses",
            "price_per_month": 49.99,
            "data_limit_gb": 10,
            "user_limit": 10
        },
        {
            "name": "Premium",
            "description": "Premium plan for large enterprises",
            "price_per_month": 199.99,
            "data_limit_gb": 100,
            "user_limit": 50
        }
    ]
    
    for plan_data in plans:
        plan = BillingPlan(**plan_data)
        db.session.add(plan)
    
    db.session.commit()
    print(f"Seeded {len(plans)} billing plans")

def seed_tenants(tenants_data):
    """Seed tenant data."""
    existing_tenants = Tenant.query.count()
    if existing_tenants > 0:
        print(f"Tenants already exist ({existing_tenants} tenants)")
        return
    
    # Get billing plans for assignment
    billing_plans = BillingPlan.query.all()
    plan_map = {plan.name: plan.plan_id for plan in billing_plans}
    
    for tenant_data in tenants_data:
        # Find billing plan ID
        billing_plan_id = plan_map.get(tenant_data.get("billing_plan"))
        
        tenant = Tenant(
            tenant_id=tenant_data["tenant_id"],
            name=tenant_data["name"],
            slug=tenant_data["slug"],
            status=tenant_data["status"],
            billing_plan_id=billing_plan_id
        )
        
        # Set created_at if provided
        if tenant_data.get("created_at"):
            tenant.created_at = datetime.fromisoformat(tenant_data["created_at"].replace('Z', '+00:00'))
        
        db.session.add(tenant)
    
    db.session.commit()
    print(f"Seeded {len(tenants_data)} tenants")

def seed_users(users_data):
    """Seed user data."""
    existing_users = User.query.count()
    if existing_users > 0:
        print(f"Users already exist ({existing_users} users)")
        return
    
    for user_data in users_data:
        user = User(
            user_id=user_data.get("user_id"),
            tenant_id=user_data["tenant_id"],
            email=user_data["email"],
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            role=user_data["role"],
            status=user_data.get("status", "active")
        )
        
        # Set password
        user.set_password(user_data.get("password", "password123"))
        
        # Set created_at if provided
        if user_data.get("created_at"):
            user.created_at = datetime.fromisoformat(user_data["created_at"].replace('Z', '+00:00'))
        
        db.session.add(user)
    
    # Add demo user
    demo_user = User(
        tenant_id=users_data[0]["tenant_id"],  # Use first tenant
        email="admin@demo.com",
        first_name="Demo",
        last_name="Admin",
        role="Admin",
        status="active"
    )
    demo_user.set_password("password123")
    db.session.add(demo_user)
    
    db.session.commit()
    print(f"Seeded {len(users_data) + 1} users (including demo user)")

def seed_sales_data(sales_data):
    """Seed sales data."""
    existing_sales = SalesData.query.count()
    if existing_sales > 0:
        print(f"Sales data already exists ({existing_sales} records)")
        return
    
    # Process in batches to avoid memory issues
    batch_size = 1000
    total_records = len(sales_data)
    
    for i in range(0, total_records, batch_size):
        batch = sales_data[i:i + batch_size]
        
        for record_data in batch:
            record = SalesData(
                record_id=record_data.get("record_id"),
                tenant_id=record_data["tenant_id"],
                sale_date=datetime.strptime(record_data["sale_date"], "%Y-%m-%d").date(),
                product_id=record_data.get("product_id"),
                product_category=record_data.get("product_category"),
                quantity=record_data["quantity"],
                unit_price=record_data["unit_price"],
                total_price=record_data["total_price"],
                customer_id=record_data.get("customer_id"),
                region=record_data.get("region"),
                source=record_data.get("source")
            )
            
            # Set uploaded_at if provided
            if record_data.get("uploaded_at"):
                record.uploaded_at = datetime.fromisoformat(record_data["uploaded_at"].replace('Z', '+00:00'))
            
            db.session.add(record)
        
        db.session.commit()
        print(f"Seeded batch {i//batch_size + 1}/{(total_records + batch_size - 1)//batch_size} ({len(batch)} records)")
    
    print(f"Seeded {total_records} sales records")

def main():
    """Main seeding function."""
    print("Starting database seeding...")
    
    with app.app_context():
        # Ensure all tables are created
        db.create_all()
        
        # Load test data
        print("Loading test data...")
        tenants_data, users_data, sales_data = load_test_data()
        
        # Seed data in order
        print("\n1. Seeding billing plans...")
        seed_billing_plans()
        
        print("\n2. Seeding tenants...")
        seed_tenants(tenants_data)
        
        print("\n3. Seeding users...")
        seed_users(users_data)
        
        print("\n4. Seeding sales data...")
        seed_sales_data(sales_data)
        
        # Print summary
        print(f"\n=== Database Seeding Complete ===")
        print(f"Billing Plans: {BillingPlan.query.count()}")
        print(f"Tenants: {Tenant.query.count()}")
        print(f"Users: {User.query.count()}")
        print(f"Sales Records: {SalesData.query.count()}")
        
        # Calculate total revenue
        total_revenue = db.session.query(db.func.sum(SalesData.total_price)).scalar() or 0
        print(f"Total Revenue: ${float(total_revenue):,.2f}")
        
        print(f"\n=== Demo Credentials ===")
        print(f"Email: admin@demo.com")
        print(f"Password: password123")

if __name__ == "__main__":
    main()

