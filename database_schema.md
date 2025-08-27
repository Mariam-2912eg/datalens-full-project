## Database Schema Design

### PostgreSQL Schema for Tenant Metadata and User Management

**Table: `tenants`**

This table stores information about each tenant (organization) in the SaaS platform. It includes essential details for multi-tenancy management.

| Column Name      | Data Type          | Constraints                               | Description                                      |
|------------------|--------------------|-------------------------------------------|--------------------------------------------------|
| `tenant_id`      | `UUID`             | `PRIMARY KEY`, `NOT NULL`, `UNIQUE`       | Unique identifier for each tenant.               |
| `name`           | `VARCHAR(255)`     | `NOT NULL`, `UNIQUE`                      | Name of the tenant organization.                 |
| `slug`           | `VARCHAR(255)`     | `NOT NULL`, `UNIQUE`                      | URL-friendly identifier for the tenant.          |
| `status`         | `VARCHAR(50)`      | `NOT NULL`, `DEFAULT 'active'`            | Current status of the tenant (e.g., 'active', 'inactive', 'suspended'). |
| `created_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Timestamp when the tenant record was created.    |
| `updated_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Last timestamp when the tenant record was updated. |
| `billing_plan_id`| `UUID`             | `FOREIGN KEY REFERENCES billing_plans(plan_id)` | Reference to the billing plan associated with the tenant. |

**Table: `users`**

This table stores user information, including their association with a specific tenant and their role within that tenant.

| Column Name      | Data Type          | Constraints                               | Description                                      |
|------------------|--------------------|-------------------------------------------|--------------------------------------------------|
| `user_id`        | `UUID`             | `PRIMARY KEY`, `NOT NULL`, `UNIQUE`       | Unique identifier for each user.                 |
| `tenant_id`      | `UUID`             | `NOT NULL`, `FOREIGN KEY REFERENCES tenants(tenant_id)` | The tenant this user belongs to.                 |
| `email`          | `VARCHAR(255)`     | `NOT NULL`, `UNIQUE`                      | User's email address, used for login.            |
| `password_hash`  | `VARCHAR(255)`     | `NOT NULL`                                | Hashed password for user authentication.         |
| `first_name`     | `VARCHAR(100)`     |                                           | User's first name.                               |
| `last_name`      | `VARCHAR(100)`     |                                           | User's last name.                                |
| `role`           | `VARCHAR(50)`      | `NOT NULL`                                | User's role within the tenant (e.g., 'Admin', 'Analyst', 'Viewer'). |
| `status`         | `VARCHAR(50)`      | `NOT NULL`, `DEFAULT 'active'`            | User account status (e.g., 'active', 'pending', 'disabled'). |
| `last_login_at`  | `TIMESTAMP`        |                                           | Timestamp of the user's last login.              |
| `created_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Timestamp when the user record was created.    |
| `updated_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Last timestamp when the user record was updated. |

**Table: `billing_plans`**

This table defines the different billing plans available in the SaaS platform.

| Column Name      | Data Type          | Constraints                               | Description                                      |
|------------------|--------------------|-------------------------------------------|--------------------------------------------------|
| `plan_id`        | `UUID`             | `PRIMARY KEY`, `NOT NULL`, `UNIQUE`       | Unique identifier for each billing plan.         |
| `name`           | `VARCHAR(100)`     | `NOT NULL`, `UNIQUE`                      | Name of the billing plan (e.g., 'Free', 'Standard', 'Premium'). |
| `description`    | `TEXT`             |                                           | Description of the plan's features.              |
| `price_per_month`| `DECIMAL(10, 2)`   | `NOT NULL`                                | Monthly price of the plan.                       |
| `data_limit_gb`  | `INTEGER`          |                                           | Data storage limit in GB for the plan.           |
| `user_limit`     | `INTEGER`          |                                           | Maximum number of users allowed for the plan.    |
| `created_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Timestamp when the plan record was created.    |
| `updated_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Last timestamp when the plan record was updated. |

**Table: `api_keys`**

This table stores API keys for programmatic data ingestion.

| Column Name      | Data Type          | Constraints                               | Description                                      |
|------------------|--------------------|-------------------------------------------|--------------------------------------------------|
| `api_key_id`     | `UUID`             | `PRIMARY KEY`, `NOT NULL`, `UNIQUE`       | Unique identifier for the API key.               |
| `tenant_id`      | `UUID`             | `NOT NULL`, `FOREIGN KEY REFERENCES tenants(tenant_id)` | The tenant this API key belongs to.              |
| `key_hash`       | `VARCHAR(255)`     | `NOT NULL`, `UNIQUE`                      | Hashed API key for secure storage.               |
| `name`           | `VARCHAR(100)`     | `NOT NULL`                                | User-defined name for the API key.               |
| `permissions`    | `JSONB`            | `NOT NULL`, `DEFAULT '{}'`                | JSON object defining permissions for the API key. |
| `is_active`      | `BOOLEAN`          | `NOT NULL`, `DEFAULT TRUE`                | Whether the API key is active.                   |
| `created_at`     | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Timestamp when the API key was created.        |
| `expires_at`     | `TIMESTAMP`        |                                           | Optional expiration date for the API key.        |




### ClickHouse/BigQuery Schema for Analytics Data

For analytics data, especially time-series sales performance data, a columnar database like ClickHouse or BigQuery is ideal due to its high performance for analytical queries and aggregation. The schema below is designed for efficient storage and querying of sales data.

**Table: `sales_data`**

This table will store the raw and processed sales data for all tenants. The `tenant_id` will be used for data isolation and partitioning.

| Column Name      | Data Type          | Constraints                               | Description                                      |
|------------------|--------------------|-------------------------------------------|--------------------------------------------------|
| `tenant_id`      | `UUID`             | `NOT NULL`                                | Identifier for the tenant this data belongs to.  |
| `record_id`      | `UUID`             | `PRIMARY KEY`, `NOT NULL`, `UNIQUE`       | Unique identifier for each sales record.         |
| `sale_date`      | `DATE`             | `NOT NULL`                                | Date of the sale.                                |
| `product_id`     | `VARCHAR(255)`     |                                           | Identifier for the product sold.                 |
| `product_category`| `VARCHAR(255)`     |                                           | Category of the product.                         |
| `quantity`       | `INT`              | `NOT NULL`                                | Quantity of the product sold.                    |
| `unit_price`     | `DECIMAL(10, 2)`   | `NOT NULL`                                | Price per unit at the time of sale.              |
| `total_price`    | `DECIMAL(10, 2)`   | `NOT NULL`                                | Total price of the sale (`quantity * unit_price`). |
| `customer_id`    | `VARCHAR(255)`     |                                           | Identifier for the customer.                     |
| `region`         | `VARCHAR(255)`     |                                           | Sales region.                                    |
| `source`         | `VARCHAR(255)`     |                                           | Source of the sale (e.g., 'online', 'store').    |
| `uploaded_at`    | `TIMESTAMP`        | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`   | Timestamp when the record was uploaded.          |

**Partitioning Strategy (Example for ClickHouse/BigQuery):**

- **By `tenant_id`:** This is crucial for multi-tenancy, ensuring data isolation and efficient querying for specific tenants. Data for different tenants can be physically separated.
- **By `sale_date` (e.g., monthly or daily partitions):** This allows for efficient time-series queries and data retention policies. For example, older partitions can be moved to cheaper storage or aggregated.

**Indexing Considerations:**

- **`tenant_id` + `sale_date`:** Essential for primary filtering and aggregation.
- **`product_category`:** Useful for category-based analysis.
- **`region`:** For geographical analysis.

**Materialized Views (Optional but Recommended for Performance):**

To achieve sub-2 second query response times for common dashboards, materialized views can pre-aggregate frequently accessed data.

**Example Materialized View: `daily_sales_summary`**

This view could aggregate daily sales totals per tenant and product category.

| Column Name      | Data Type          | Description                                      |
|------------------|--------------------|--------------------------------------------------|
| `tenant_id`      | `UUID`             | Identifier for the tenant.                       |
| `sale_date`      | `DATE`             | Date of the aggregated sales.                    |
| `product_category`| `VARCHAR(255)`     | Category of the product.                         |
| `total_quantity_sold`| `INT`              | Total quantity sold for the day/category.        |
| `total_revenue`  | `DECIMAL(10, 2)`   | Total revenue for the day/category.              |

This approach ensures that analytical queries are highly performant, even with large datasets, by leveraging the strengths of columnar databases and pre-aggregation techniques.



