#!/usr/bin/env python3
"""
Test Data Generator for DataLens Platform
Generates realistic test data for tenants, users, and sales data.
"""

import json
import csv
import random
from datetime import datetime, timedelta
from decimal import Decimal
import uuid

# Sample data for realistic generation
COMPANY_NAMES = [
    "TechCorp Solutions", "Global Dynamics", "Innovate Systems", "Digital Ventures",
    "Smart Analytics", "Future Tech", "Data Insights", "Cloud Solutions",
    "Enterprise Systems", "Business Intelligence Co"
]

PRODUCT_CATEGORIES = [
    "Electronics", "Clothing", "Books", "Home & Garden", "Sports & Outdoors",
    "Health & Beauty", "Automotive", "Toys & Games", "Food & Beverages", "Office Supplies"
]

REGIONS = [
    "North America", "Europe", "Asia Pacific", "Latin America", "Middle East & Africa",
    "United States", "Canada", "United Kingdom", "Germany", "France", "Japan", "Australia"
]

SOURCES = ["online", "store", "mobile_app", "phone", "partner"]

FIRST_NAMES = [
    "John", "Jane", "Michael", "Sarah", "David", "Emily", "Robert", "Lisa",
    "James", "Maria", "William", "Jennifer", "Richard", "Linda", "Charles", "Patricia"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"
]

def generate_tenant_data(num_tenants=10):
    """Generate tenant test data."""
    tenants = []
    
    for i in range(num_tenants):
        company_name = random.choice(COMPANY_NAMES)
        slug = company_name.lower().replace(" ", "-").replace("&", "and")
        
        tenant = {
            "tenant_id": str(uuid.uuid4()),
            "name": f"{company_name} {i+1}",
            "slug": f"{slug}-{i+1}",
            "status": random.choice(["active", "active", "active", "inactive"]),  # 75% active
            "created_at": (datetime.now() - timedelta(days=random.randint(30, 365))).isoformat(),
            "billing_plan": random.choice(["Free", "Standard", "Premium"])
        }
        tenants.append(tenant)
    
    return tenants

def generate_user_data(tenants, users_per_tenant=5):
    """Generate user test data for each tenant."""
    users = []
    
    for tenant in tenants:
        for i in range(random.randint(2, users_per_tenant)):
            first_name = random.choice(FIRST_NAMES)
            last_name = random.choice(LAST_NAMES)
            email = f"{first_name.lower()}.{last_name.lower()}@{tenant['slug']}.com"
            
            user = {
                "user_id": str(uuid.uuid4()),
                "tenant_id": tenant["tenant_id"],
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "role": random.choice(["Admin", "Analyst", "Analyst", "Viewer"]),  # More analysts
                "status": "active",
                "created_at": (datetime.now() - timedelta(days=random.randint(1, 180))).isoformat(),
                "password": "password123"  # Default password for testing
            }
            users.append(user)
    
    return users

def generate_sales_data(tenants, records_per_tenant=1000):
    """Generate sales test data for each tenant."""
    sales_data = []
    
    for tenant in tenants:
        for i in range(random.randint(500, records_per_tenant)):
            # Generate random date within last 6 months
            sale_date = datetime.now() - timedelta(days=random.randint(1, 180))
            
            # Generate product data
            product_category = random.choice(PRODUCT_CATEGORIES)
            product_id = f"PROD{random.randint(1000, 9999)}"
            
            # Generate realistic pricing based on category
            if product_category == "Electronics":
                unit_price = round(random.uniform(50, 2000), 2)
            elif product_category == "Clothing":
                unit_price = round(random.uniform(20, 300), 2)
            elif product_category == "Books":
                unit_price = round(random.uniform(10, 50), 2)
            else:
                unit_price = round(random.uniform(15, 500), 2)
            
            quantity = random.randint(1, 10)
            total_price = round(unit_price * quantity, 2)
            
            record = {
                "record_id": str(uuid.uuid4()),
                "tenant_id": tenant["tenant_id"],
                "sale_date": sale_date.strftime("%Y-%m-%d"),
                "product_id": product_id,
                "product_category": product_category,
                "quantity": quantity,
                "unit_price": unit_price,
                "total_price": total_price,
                "customer_id": f"CUST{random.randint(10000, 99999)}",
                "region": random.choice(REGIONS),
                "source": random.choice(SOURCES),
                "uploaded_at": datetime.now().isoformat()
            }
            sales_data.append(record)
    
    return sales_data

def save_to_json(data, filename):
    """Save data to JSON file."""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    print(f"Saved {len(data)} records to {filename}")

def save_to_csv(data, filename):
    """Save data to CSV file."""
    if not data:
        return
    
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} records to {filename}")

def generate_sample_csv_for_upload(tenant_id, num_records=100):
    """Generate a sample CSV file for testing data upload."""
    records = []
    
    for i in range(num_records):
        # Generate random date within last 30 days
        sale_date = datetime.now() - timedelta(days=random.randint(1, 30))
        
        product_category = random.choice(PRODUCT_CATEGORIES)
        
        # Generate realistic pricing
        if product_category == "Electronics":
            unit_price = round(random.uniform(50, 1000), 2)
        elif product_category == "Clothing":
            unit_price = round(random.uniform(20, 200), 2)
        elif product_category == "Books":
            unit_price = round(random.uniform(10, 40), 2)
        else:
            unit_price = round(random.uniform(15, 300), 2)
        
        quantity = random.randint(1, 5)
        total_price = round(unit_price * quantity, 2)
        
        record = {
            "sale_date": sale_date.strftime("%Y-%m-%d"),
            "product_id": f"PROD{random.randint(1000, 9999)}",
            "product_category": product_category,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_price": total_price,
            "customer_id": f"CUST{random.randint(10000, 99999)}",
            "region": random.choice(REGIONS),
            "source": random.choice(SOURCES)
        }
        records.append(record)
    
    filename = f"sample_sales_data_{tenant_id[:8]}.csv"
    save_to_csv(records, filename)
    return filename

def main():
    """Generate all test data."""
    print("Generating test data for DataLens platform...")
    
    # Generate tenants
    print("\n1. Generating tenant data...")
    tenants = generate_tenant_data(10)
    save_to_json(tenants, "test_tenants.json")
    
    # Generate users
    print("\n2. Generating user data...")
    users = generate_user_data(tenants, 5)
    save_to_json(users, "test_users.json")
    
    # Generate sales data
    print("\n3. Generating sales data...")
    sales_data = generate_sales_data(tenants, 1000)
    save_to_json(sales_data, "test_sales_data.json")
    save_to_csv(sales_data, "test_sales_data.csv")
    
    # Generate sample CSV files for each tenant
    print("\n4. Generating sample CSV files for upload testing...")
    for tenant in tenants[:3]:  # Generate for first 3 tenants
        filename = generate_sample_csv_for_upload(tenant["tenant_id"], 50)
        print(f"Generated sample CSV: {filename}")
    
    # Generate summary
    print(f"\n=== Test Data Generation Complete ===")
    print(f"Tenants: {len(tenants)}")
    print(f"Users: {len(users)}")
    print(f"Sales Records: {len(sales_data)}")
    print(f"Total Revenue: ${sum(record['total_price'] for record in sales_data):,.2f}")
    
    # Create a demo user for easy testing
    demo_tenant = tenants[0]
    demo_user = {
        "tenant_id": demo_tenant["tenant_id"],
        "email": "admin@demo.com",
        "password": "password123",
        "first_name": "Demo",
        "last_name": "Admin",
        "role": "Admin"
    }
    
    print(f"\n=== Demo Credentials ===")
    print(f"Email: {demo_user['email']}")
    print(f"Password: {demo_user['password']}")
    print(f"Tenant: {demo_tenant['name']}")
    
    # Save demo credentials
    with open("demo_credentials.json", "w") as f:
        json.dump({
            "tenant": demo_tenant,
            "user": demo_user
        }, f, indent=2)

if __name__ == "__main__":
    main()

