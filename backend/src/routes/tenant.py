from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt
from src.models.tenant import Tenant, BillingPlan, db
from src.utils.auth_utils import require_role

tenant_bp = Blueprint('tenant', __name__)

@tenant_bp.route('/tenants/<tenant_id>', methods=['GET'])
@jwt_required()
def get_tenant(tenant_id):
    """Get tenant details. Requires Admin role."""
    try:
        claims = get_jwt()
        user_tenant_id = claims.get('tenant_id')
        user_role = claims.get('role')
        
        # Users can only access their own tenant, unless they're super admin
        if tenant_id != user_tenant_id and user_role != 'SuperAdmin':
            return jsonify({'error': 'Access denied'}), 403
        
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        return jsonify({'tenant': tenant.to_dict()}), 200
        
    except Exception as e:
        current_app.logger.error(f"Get tenant error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@tenant_bp.route('/tenants', methods=['POST'])
def create_tenant():
    """Create a new tenant. This endpoint is typically used during onboarding."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'slug']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if tenant name or slug already exists
        existing_tenant = Tenant.query.filter(
            (Tenant.name == data['name']) | (Tenant.slug == data['slug'])
        ).first()
        
        if existing_tenant:
            return jsonify({'error': 'Tenant with this name or slug already exists'}), 400
        
        # Validate billing plan if provided
        billing_plan_id = data.get('billing_plan_id')
        if billing_plan_id:
            billing_plan = BillingPlan.query.filter_by(plan_id=billing_plan_id).first()
            if not billing_plan:
                return jsonify({'error': 'Invalid billing plan'}), 400
        
        # Create new tenant
        tenant = Tenant(
            name=data['name'],
            slug=data['slug'],
            billing_plan_id=billing_plan_id
        )
        
        db.session.add(tenant)
        db.session.commit()
        
        return jsonify({
            'message': 'Tenant created successfully',
            'tenant': tenant.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Create tenant error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@tenant_bp.route('/tenants/<tenant_id>', methods=['PUT'])
@jwt_required()
def update_tenant(tenant_id):
    """Update tenant details. Requires Admin role."""
    try:
        claims = get_jwt()
        user_tenant_id = claims.get('tenant_id')
        user_role = claims.get('role')
        
        # Users can only update their own tenant, and must be Admin
        if tenant_id != user_tenant_id:
            return jsonify({'error': 'Access denied'}), 403
        
        if user_role not in ['Admin', 'SuperAdmin']:
            return jsonify({'error': 'Admin role required'}), 403
        
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            # Check if new name conflicts with existing tenant
            existing = Tenant.query.filter(
                Tenant.name == data['name'],
                Tenant.tenant_id != tenant_id
            ).first()
            if existing:
                return jsonify({'error': 'Tenant with this name already exists'}), 400
            tenant.name = data['name']
        
        if 'status' in data:
            valid_statuses = ['active', 'inactive', 'suspended']
            if data['status'] not in valid_statuses:
                return jsonify({'error': f'Status must be one of: {", ".join(valid_statuses)}'}), 400
            tenant.status = data['status']
        
        if 'billing_plan_id' in data:
            if data['billing_plan_id']:
                billing_plan = BillingPlan.query.filter_by(plan_id=data['billing_plan_id']).first()
                if not billing_plan:
                    return jsonify({'error': 'Invalid billing plan'}), 400
            tenant.billing_plan_id = data['billing_plan_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Tenant updated successfully',
            'tenant': tenant.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Update tenant error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@tenant_bp.route('/billing-plans', methods=['GET'])
def get_billing_plans():
    """Get all available billing plans."""
    try:
        plans = BillingPlan.query.all()
        return jsonify({
            'billing_plans': [plan.to_dict() for plan in plans]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Get billing plans error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@tenant_bp.route('/billing-plans', methods=['POST'])
def create_billing_plan():
    """Create a new billing plan. This is typically an admin-only operation."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'price_per_month']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if plan name already exists
        existing_plan = BillingPlan.query.filter_by(name=data['name']).first()
        if existing_plan:
            return jsonify({'error': 'Billing plan with this name already exists'}), 400
        
        # Create new billing plan
        plan = BillingPlan(
            name=data['name'],
            description=data.get('description', ''),
            price_per_month=data['price_per_month'],
            data_limit_gb=data.get('data_limit_gb'),
            user_limit=data.get('user_limit')
        )
        
        db.session.add(plan)
        db.session.commit()
        
        return jsonify({
            'message': 'Billing plan created successfully',
            'billing_plan': plan.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Create billing plan error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

