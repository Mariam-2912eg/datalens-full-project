## API Specification (OpenAPI/Swagger)

This section outlines the RESTful API endpoints for the DataLens platform, following OpenAPI 3.0 specifications. The API will be designed to support multi-tenancy, secure authentication, and efficient data operations.

### Authentication Service

**Base URL:** `/auth`

**1. User Login**

- **Endpoint:** `/auth/login`
- **Method:** `POST`
- **Description:** Authenticates a user and returns JWT and refresh tokens.
- **Request Body:**
  ```json
  {
    "email": "string",
    "password": "string"
  }
  ```
- **Responses:**
  - `200 OK`:
    ```json
    {
      "access_token": "string",
      "refresh_token": "string",
      "token_type": "bearer",
      "expires_in": "integer"
    }
    ```
  - `401 Unauthorized`: Invalid credentials.

**2. Token Refresh**

- **Endpoint:** `/auth/refresh`
- **Method:** `POST`
- **Description:** Refreshes an expired access token using a refresh token.
- **Request Body:**
  ```json
  {
    "refresh_token": "string"
  }
  ```
- **Responses:**
  - `200 OK`:
    ```json
    {
      "access_token": "string",
      "token_type": "bearer",
      "expires_in": "integer"
    }
    ```
  - `401 Unauthorized`: Invalid or expired refresh token.

**3. User Registration**

- **Endpoint:** `/auth/register`
- **Method:** `POST`
- **Description:** Registers a new user for a specific tenant.
- **Request Body:**
  ```json
  {
    "tenant_id": "string",
    "email": "string",
    "password": "string",
    "first_name": "string",
    "last_name": "string",
    "role": "string" // e.g., 'Admin', 'Analyst', 'Viewer'
  }
  ```
- **Responses:**
  - `201 Created`: User successfully registered.
  - `400 Bad Request`: Invalid input or email already exists.

### Tenant Management Service

**Base URL:** `/tenants`

**1. Get Tenant Details**

- **Endpoint:** `/tenants/{tenant_id}`
- **Method:** `GET`
- **Description:** Retrieves details for a specific tenant. Requires Admin role.
- **Parameters:**
  - `tenant_id`: Path parameter (UUID) - The ID of the tenant.
- **Responses:**
  - `200 OK`:
    ```json
    {
      "tenant_id": "string",
      "name": "string",
      "slug": "string",
      "status": "string",
      "created_at": "string",
      "updated_at": "string",
      "billing_plan_id": "string"
    }
    ```
  - `404 Not Found`: Tenant not found.
  - `403 Forbidden`: User does not have permission.

**2. Create New Tenant**

- **Endpoint:** `/tenants`
- **Method:** `POST`
- **Description:** Creates a new tenant organization. Requires super-admin privileges (not exposed to regular users).
- **Request Body:**
  ```json
  {
    "name": "string",
    "slug": "string",
    "billing_plan_id": "string"
  }
  ```
- **Responses:**
  - `201 Created`: Tenant successfully created.
  - `400 Bad Request`: Invalid input or slug already exists.

### Data Ingestion Service

**Base URL:** `/data`

**1. Upload CSV Data**

- **Endpoint:** `/data/upload/csv`
- **Method:** `POST`
- **Description:** Uploads sales data via CSV file for the authenticated tenant.
- **Request Body:** `multipart/form-data` with a file field named `file`.
- **Responses:**
  - `202 Accepted`: Data upload initiated and queued for processing.
  - `400 Bad Request`: Invalid file format or content.
  - `413 Payload Too Large`: CSV file exceeds size limit.

**2. Ingest Data via API**

- **Endpoint:** `/data/ingest`
- **Method:** `POST`
- **Description:** Ingests a batch of sales records for the authenticated tenant.
- **Request Body:**
  ```json
  [
    {
      "sale_date": "YYYY-MM-DD",
      "product_id": "string",
      "product_category": "string",
      "quantity": "integer",
      "unit_price": "number",
      "total_price": "number",
      "customer_id": "string",
      "region": "string",
      "source": "string"
    }
    // ... more sales records
  ]
  ```
- **Responses:**
  - `202 Accepted`: Data ingestion initiated and queued for processing.
  - `400 Bad Request`: Invalid data format.

### Analytics Service

**Base URL:** `/analytics`

**1. Get Dashboard Summary**

- **Endpoint:** `/analytics/summary`
- **Method:** `GET`
- **Description:** Retrieves high-level sales summary for the authenticated tenant.
- **Query Parameters:**
  - `start_date`: (Optional) `YYYY-MM-DD`
  - `end_date`: (Optional) `YYYY-MM-DD`
- **Responses:**
  - `200 OK`:
    ```json
    {
      "total_revenue": "number",
      "total_sales": "integer",
      "average_sale_value": "number",
      "top_products": [
        {"product_id": "string", "revenue": "number"}
      ],
      "sales_by_region": [
        {"region": "string", "revenue": "number"}
      ]
    }
    ```

**2. Get Sales Trends**

- **Endpoint:** `/analytics/trends`
- **Method:** `GET`
- **Description:** Retrieves sales trend data over time.
- **Query Parameters:**
  - `interval`: `string` (e.g., `daily`, `weekly`, `monthly`)
  - `start_date`: `YYYY-MM-DD`
  - `end_date`: `YYYY-MM-DD`
- **Responses:**
  - `200 OK`:
    ```json
    [
      {
        "date": "YYYY-MM-DD",
        "revenue": "number",
        "sales_count": "integer"
      }
      // ... more trend data
    ]
    ```

**3. Get Product Performance**

- **Endpoint:** `/analytics/products`
- **Method:** `GET`
- **Description:** Retrieves performance metrics for products.
- **Query Parameters:**
  - `category`: (Optional) `string`
  - `limit`: (Optional) `integer` (default: 10)
- **Responses:**
  - `200 OK`:
    ```json
    [
      {
        "product_id": "string",
        "product_name": "string",
        "total_revenue": "number",
        "total_quantity_sold": "integer"
      }
      // ... more product data
    ]
    ```

### Billing and Usage Service

**Base URL:** `/billing`

**1. Get Current Usage**

- **Endpoint:** `/billing/usage`
- **Method:** `GET`
- **Description:** Retrieves current usage metrics for the authenticated tenant.
- **Responses:**
  - `200 OK`:
    ```json
    {
      "data_stored_gb": "number",
      "api_calls_count": "integer",
      "report_exports_count": "integer",
      "current_billing_period_start": "string",
      "current_billing_period_end": "string"
    }
    ```

**2. Get Invoices**

- **Endpoint:** `/billing/invoices`
- **Method:** `GET`
- **Description:** Retrieves a list of past invoices for the authenticated tenant.
- **Responses:**
  - `200 OK`:
    ```json
    [
      {
        "invoice_id": "string",
        "period_start": "string",
        "period_end": "string",
        "amount": "number",
        "status": "string",
        "download_url": "string"
      }
      // ... more invoices
    ]
    ```

### Notification Service

**Base URL:** `/notifications`

**1. Get User Notifications**

- **Endpoint:** `/notifications`
- **Method:** `GET`
- **Description:** Retrieves unread notifications for the authenticated user.
- **Responses:**
  - `200 OK`:
    ```json
    [
      {
        "notification_id": "string",
        "message": "string",
        "type": "string",
        "created_at": "string",
        "is_read": "boolean"
      }
      // ... more notifications
    ]
    ```

**2. Mark Notification as Read**

- **Endpoint:** `/notifications/{notification_id}/read`
- **Method:** `PUT`
- **Description:** Marks a specific notification as read.
- **Parameters:**
  - `notification_id`: Path parameter (UUID) - The ID of the notification to mark as read.
- **Responses:**
  - `204 No Content`: Notification successfully marked as read.
  - `404 Not Found`: Notification not found.

This API specification provides a comprehensive overview of the core functionalities required for the DataLens MVP. Further details, including error codes, authentication mechanisms (e.g., JWT in headers), and specific data formats, will be elaborated during implementation.


