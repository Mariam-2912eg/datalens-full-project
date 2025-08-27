from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
from src.models.sales_data import SalesData, db
from src.utils.auth_utils import get_current_tenant_id, require_role
import csv
import io
import os
from datetime import datetime
from decimal import Decimal

data_bp = Blueprint('data', __name__)

ALLOWED_EXTENSIONS = {'csv'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_sales_record(record, row_num):
    """Validate a single sales record."""
    errors = []
    
    # Required fields
    required_fields = ['sale_date', 'quantity', 'unit_price', 'total_price']
    for field in required_fields:
        if not record.get(field):
            errors.append(f"Row {row_num}: {field} is required")
    
    # Validate date format
    if record.get('sale_date'):
        try:
            datetime.strptime(record['sale_date'], '%Y-%m-%d')
        except ValueError:
            errors.append(f"Row {row_num}: sale_date must be in YYYY-MM-DD format")
    
    # Validate numeric fields
    numeric_fields = ['quantity', 'unit_price', 'total_price']
    for field in numeric_fields:
        if record.get(field):
            try:
                float(record[field])
            except (ValueError, TypeError):
                errors.append(f"Row {row_num}: {field} must be a valid number")
    
    return errors

@data_bp.route('/upload/csv', methods=['POST'])
@jwt_required()
def upload_csv():
    """Upload sales data via CSV file."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only CSV files are allowed'}), 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({'error': f'File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB'}), 413
        
        # Read and validate CSV content
        try:
            content = file.read().decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(content))
            
            # Expected CSV columns
            expected_columns = ['sale_date', 'product_id', 'product_category', 'quantity', 
                              'unit_price', 'total_price', 'customer_id', 'region', 'source']
            
            # Validate CSV headers
            if not csv_reader.fieldnames:
                return jsonify({'error': 'CSV file appears to be empty or invalid'}), 400
            
            missing_columns = set(expected_columns) - set(csv_reader.fieldnames)
            if missing_columns:
                return jsonify({
                    'error': f'Missing required columns: {", ".join(missing_columns)}'
                }), 400
            
            # Process CSV rows
            sales_records = []
            validation_errors = []
            row_count = 0
            
            for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 because row 1 is headers
                row_count += 1
                
                # Validate row
                errors = validate_sales_record(row, row_num)
                if errors:
                    validation_errors.extend(errors)
                    continue
                
                # Create sales record
                try:
                    sales_record = SalesData(
                        tenant_id=tenant_id,
                        sale_date=datetime.strptime(row['sale_date'], '%Y-%m-%d').date(),
                        product_id=row.get('product_id', ''),
                        product_category=row.get('product_category', ''),
                        quantity=int(row['quantity']),
                        unit_price=Decimal(str(row['unit_price'])),
                        total_price=Decimal(str(row['total_price'])),
                        customer_id=row.get('customer_id', ''),
                        region=row.get('region', ''),
                        source=row.get('source', 'csv_upload')
                    )
                    sales_records.append(sales_record)
                    
                except Exception as e:
                    validation_errors.append(f"Row {row_num}: Error processing record - {str(e)}")
            
            # Return validation errors if any
            if validation_errors:
                return jsonify({
                    'error': 'Validation errors found',
                    'validation_errors': validation_errors[:10]  # Limit to first 10 errors
                }), 400
            
            # Save records to database
            if sales_records:
                db.session.add_all(sales_records)
                db.session.commit()
                
                return jsonify({
                    'message': 'CSV data uploaded successfully',
                    'records_processed': len(sales_records),
                    'total_rows': row_count
                }), 202
            else:
                return jsonify({'error': 'No valid records found in CSV'}), 400
                
        except UnicodeDecodeError:
            return jsonify({'error': 'Invalid file encoding. Please use UTF-8 encoding'}), 400
        except csv.Error as e:
            return jsonify({'error': f'CSV parsing error: {str(e)}'}), 400
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"CSV upload error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@data_bp.route('/ingest', methods=['POST'])
@jwt_required()
def ingest_data():
    """Ingest sales data via API."""
    try:
        tenant_id = get_current_tenant_id()
        data = request.get_json()
        
        if not data or not isinstance(data, list):
            return jsonify({'error': 'Request body must be a list of sales records'}), 400
        
        if len(data) > 1000:  # Limit batch size
            return jsonify({'error': 'Maximum 1000 records per batch'}), 400
        
        sales_records = []
        validation_errors = []
        
        for idx, record in enumerate(data):
            # Validate record
            errors = validate_sales_record(record, idx + 1)
            if errors:
                validation_errors.extend(errors)
                continue
            
            # Create sales record
            try:
                sales_record = SalesData(
                    tenant_id=tenant_id,
                    sale_date=datetime.strptime(record['sale_date'], '%Y-%m-%d').date(),
                    product_id=record.get('product_id', ''),
                    product_category=record.get('product_category', ''),
                    quantity=int(record['quantity']),
                    unit_price=Decimal(str(record['unit_price'])),
                    total_price=Decimal(str(record['total_price'])),
                    customer_id=record.get('customer_id', ''),
                    region=record.get('region', ''),
                    source=record.get('source', 'api_ingest')
                )
                sales_records.append(sales_record)
                
            except Exception as e:
                validation_errors.append(f"Record {idx + 1}: Error processing record - {str(e)}")
        
        # Return validation errors if any
        if validation_errors:
            return jsonify({
                'error': 'Validation errors found',
                'validation_errors': validation_errors
            }), 400
        
        # Save records to database
        if sales_records:
            db.session.add_all(sales_records)
            db.session.commit()
            
            return jsonify({
                'message': 'Data ingested successfully',
                'records_processed': len(sales_records)
            }), 202
        else:
            return jsonify({'error': 'No valid records provided'}), 400
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Data ingestion error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@data_bp.route('/sales', methods=['GET'])
@jwt_required()
def get_sales_data():
    """Get sales data for the current tenant with pagination."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 50, type=int), 100)  # Max 100 per page
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        product_category = request.args.get('product_category')
        
        # Build query
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        
        # Apply filters
        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date >= start_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date <= end_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        if product_category:
            query = query.filter(SalesData.product_category.ilike(f'%{product_category}%'))
        
        # Order by sale_date descending
        query = query.order_by(SalesData.sale_date.desc())
        
        # Paginate
        pagination = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'sales_data': [record.to_dict() for record in pagination.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Get sales data error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

