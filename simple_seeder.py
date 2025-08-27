#!/usr/bin/env python3
"""
Simple Database Seeder for DataLens Platform
Creates and seeds the database with test data.
"""

import json
import sqlite3
import os
from datetime import datetime

def create_database():
    """Create the SQLite database and tables."""
    db_path = os.path.join('datalens-backend', 'src', 'database', 'app.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create billing_plans table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS billing_plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL UNIQUE,
            description TEXT,
            price_per_month DECIMAL(10, 2) NOT NULL,
            data_limit_gb INTEGER NOT NULL,
            user_limit INTEGER NOT NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create tenants table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tenants (
            tenant_id VARCHAR(36) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            slug VARCHAR(255) NOT NULL UNIQUE,
            status VARCHAR(50) NOT NULL DEFAULT 'active',
            billing_plan_id INTEGER,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id VARCHAR(36) PRIMARY KEY,
            tenant_id VARCHAR(36) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            first_name VARCHAR(100),
            last_name VARCHAR(100),
            role VARCHAR(50) NOT NULL,
            status VARCHAR(50) NOT NULL DEFAULT 'active',
            last_login_at DATETIME,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create sales_data table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales_data (
            record_id VARCHAR(36) PRIMARY KEY,
            tenant_id VARCHAR(36) NOT NULL,
            sale_date DATE NOT NULL,
            product_id VARCHAR(255),
            product_category VARCHAR(255),
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10, 2) NOT NULL,
            total_price DECIMAL(10, 2) NOT NULL,
            customer_id VARCHAR(255),
            region VARCHAR(255),
            source VARCHAR(255),
            uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create api_keys table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_keys (
            key_id VARCHAR(36) PRIMARY KEY,
            tenant_id VARCHAR(36) NOT NULL,
            key_name VARCHAR(255) NOT NULL,
            api_key VARCHAR(255) NOT NULL UNIQUE,
            permissions TEXT,
            status VARCHAR(50) NOT NULL DEFAULT 'active',
            last_used_at DATETIME,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            expires_at DATETIME
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database created at {db_path}")

def seed_billing_plans():
    """Seed billing plans."""
    db_path = os.path.join('datalens-backend', 'src', 'database', 'app.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if plans already exist
    cursor.execute("SELECT COUNT(*) FROM billing_plans")
    if cursor.fetchone()[0] > 0:
        print("Billing plans already exist")
        conn.close()
        return
    
    plans = [
        ("Free", "Free tier with basic features", 0, 1, 3),
        ("Standard", "Standard plan for growing businesses", 49.99, 10, 10),
        ("Premium", "Premium plan for large enterprises", 199.99, 100, 50)
    ]
    
    cursor.executemany('''
        INSERT INTO billing_plans (name, description, price_per_month, data_limit_gb, user_limit)
        VALUES (?, ?, ?, ?, ?)
    ''', plans)
    
    conn.commit()
    conn.close()
    print(f"Seeded {len(plans)} billing plans")

def seed_test_data():
    """Seed test data from JSON files."""
    db_path = os.path.join('datalens-backend', 'src', 'database', 'app.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Load test data
    with open('test_tenants.json', 'r') as f:
        tenants_data = json.load(f)
    
    with open('test_users.json', 'r') as f:
        users_data = json.load(f)
    
    with open('test_sales_data.json', 'r') as f:
        sales_data = json.load(f)
    
    # Seed tenants
    cursor.execute("SELECT COUNT(*) FROM tenants")
    if cursor.fetchone()[0] == 0:
        for tenant in tenants_data:
            # Get billing plan ID
            cursor.execute("SELECT plan_id FROM billing_plans WHERE name = ?", (tenant.get("billing_plan", "Free"),))
            result = cursor.fetchone()
            billing_plan_id = result[0] if result else 1
            
            cursor.execute('''
                INSERT INTO tenants (tenant_id, name, slug, status, billing_plan_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                tenant["tenant_id"],
                tenant["name"],
                tenant["slug"],
                tenant["status"],
                billing_plan_id,
                tenant.get("created_at", datetime.now().isoformat())
            ))
        print(f"Seeded {len(tenants_data)} tenants")
    else:
        print("Tenants already exist")
    
    # Seed users (including demo user)
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        # Hash password for demo user (using werkzeug)
        from werkzeug.security import generate_password_hash
        
        for user in users_data:
            cursor.execute('''
                INSERT INTO users (user_id, tenant_id, email, password_hash, first_name, last_name, role, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user.get("user_id", f"user_{user['email'].split('@')[0]}"),
                user["tenant_id"],
                user["email"],
                generate_password_hash(user.get("password", "password123")),
                user["first_name"],
                user["last_name"],
                user["role"],
                user.get("status", "active"),
                user.get("created_at", datetime.now().isoformat()),
                user.get("updated_at", datetime.now().isoformat())
            ))
        
        # Add demo user
        demo_tenant_id = tenants_data[0]["tenant_id"]
        cursor.execute('''
            INSERT INTO users (user_id, tenant_id, email, password_hash, first_name, last_name, role, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            "demo_admin_user",
            demo_tenant_id,
            "admin@demo.com",
            generate_password_hash("password123"),
            "Demo",
            "Admin",
            "Admin",
            "active",
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        print(f"Seeded {len(users_data) + 1} users (including demo user)")
    else:
        print("Users already exist")
    
    # Seed sales data in batches
    cursor.execute("SELECT COUNT(*) FROM sales_data")
    if cursor.fetchone()[0] == 0:
        batch_size = 1000
        for i in range(0, len(sales_data), batch_size):
            batch = sales_data[i:i + batch_size]
            
            for record in batch:
                cursor.execute('''
                    INSERT INTO sales_data (
                        record_id, tenant_id, sale_date, product_id, product_category,
                        quantity, unit_price, total_price, customer_id, region, source, uploaded_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    record.get("record_id", f"record_{i}"),
                    record["tenant_id"],
                    record["sale_date"],
                    record.get("product_id"),
                    record.get("product_category"),
                    record["quantity"],
                    record["unit_price"],
                    record["total_price"],
                    record.get("customer_id"),
                    record.get("region"),
                    record.get("source"),
                    record.get("uploaded_at", datetime.now().isoformat())
                ))
            
            conn.commit()
            print(f"Seeded batch {i//batch_size + 1} ({len(batch)} records)")
        
        print(f"Seeded {len(sales_data)} sales records")
    else:
        print("Sales data already exists")
    
    conn.commit()
    conn.close()

def print_summary():
    """Print database summary."""
    db_path = os.path.join('datalens-backend', 'src', 'database', 'app.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM billing_plans")
    billing_plans_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM tenants")
    tenants_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM users")
    users_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM sales_data")
    sales_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(total_price) FROM sales_data")
    total_revenue = cursor.fetchone()[0] or 0
    
    conn.close()
    
    print(f"\n=== Database Summary ===")
    print(f"Billing Plans: {billing_plans_count}")
    print(f"Tenants: {tenants_count}")
    print(f"Users: {users_count}")
    print(f"Sales Records: {sales_count}")
    print(f"Total Revenue: ${float(total_revenue):,.2f}")
    
    print(f"\n=== Demo Credentials ===")
    print(f"Email: admin@demo.com")
    print(f"Password: password123")

def main():
    """Main function."""
    print("Setting up DataLens database...")
    
    create_database()
    seed_billing_plans()
    seed_test_data()
    print_summary()
    
    print("\nDatabase setup complete!")

if __name__ == "__main__":
    main()

