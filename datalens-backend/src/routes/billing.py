from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required
from sqlalchemy import func, and_
from src.models.sales_data import SalesData, db
from src.models.tenant import Tenant, BillingPlan
from src.utils.auth_utils import get_current_tenant_id, get_current_user_role, require_role
from datetime import datetime, timedelta
from decimal import Decimal

billing_bp = Blueprint('billing', __name__)

@billing_bp.route('/usage', methods=['GET'])
@jwt_required()
def get_current_usage():
    """Get current usage metrics for the authenticated tenant."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get tenant information
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        # Calculate current billing period (monthly)
        now = datetime.utcnow()
        period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            period_end = period_start.replace(year=now.year + 1, month=1) - timedelta(seconds=1)
        else:
            period_end = period_start.replace(month=now.month + 1) - timedelta(seconds=1)
        
        # Calculate data stored (approximate based on sales records)
        # In a real implementation, this would be more sophisticated
        total_records = SalesData.query.filter_by(tenant_id=tenant_id).count()
        estimated_data_gb = (total_records * 0.001)  # Rough estimate: 1KB per record
        
        # Calculate API calls count (this would be tracked in a separate table in production)
        # For now, we'll use a placeholder
        api_calls_count = total_records * 2  # Rough estimate
        
        # Calculate report exports count (placeholder)
        report_exports_count = 0  # Would be tracked separately
        
        # Get billing plan limits
        billing_plan = None
        if tenant.billing_plan_id:
            billing_plan = BillingPlan.query.filter_by(plan_id=tenant.billing_plan_id).first()
        
        usage_data = {
            'data_stored_gb': round(estimated_data_gb, 3),
            'api_calls_count': api_calls_count,
            'report_exports_count': report_exports_count,
            'current_billing_period_start': period_start.isoformat(),
            'current_billing_period_end': period_end.isoformat(),
            'billing_plan': billing_plan.to_dict() if billing_plan else None,
            'usage_limits': {
                'data_limit_gb': billing_plan.data_limit_gb if billing_plan else None,
                'user_limit': billing_plan.user_limit if billing_plan else None,
                'data_usage_percentage': round((estimated_data_gb / billing_plan.data_limit_gb * 100), 2) if billing_plan and billing_plan.data_limit_gb else None
            }
        }
        
        return jsonify(usage_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Get usage error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@billing_bp.route('/invoices', methods=['GET'])
@jwt_required()
@require_role(['Admin', 'SuperAdmin'])
def get_invoices():
    """Get invoices for the authenticated tenant. Requires Admin role."""
    try:
        tenant_id = get_current_tenant_id()
        
        # In a real implementation, this would query an invoices table
        # For now, we'll generate mock invoice data
        
        # Get tenant and billing plan
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        billing_plan = None
        if tenant.billing_plan_id:
            billing_plan = BillingPlan.query.filter_by(plan_id=tenant.billing_plan_id).first()
        
        # Generate mock invoices for the last 6 months
        invoices = []
        now = datetime.utcnow()
        
        for i in range(6):
            # Calculate period
            if now.month - i <= 0:
                period_month = 12 + (now.month - i)
                period_year = now.year - 1
            else:
                period_month = now.month - i
                period_year = now.year
            
            period_start = datetime(period_year, period_month, 1)
            if period_month == 12:
                period_end = datetime(period_year + 1, 1, 1) - timedelta(seconds=1)
            else:
                period_end = datetime(period_year, period_month + 1, 1) - timedelta(seconds=1)
            
            # Calculate amount based on billing plan
            amount = float(billing_plan.price_per_month) if billing_plan else 0
            
            invoice = {
                'invoice_id': f"INV-{tenant_id[:8]}-{period_year}{period_month:02d}",
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'amount': amount,
                'status': 'paid' if i > 0 else 'pending',
                'download_url': f"/api/billing/invoices/INV-{tenant_id[:8]}-{period_year}{period_month:02d}/download"
            }
            invoices.append(invoice)
        
        return jsonify(invoices), 200
        
    except Exception as e:
        current_app.logger.error(f"Get invoices error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@billing_bp.route('/invoices/<invoice_id>/download', methods=['GET'])
@jwt_required()
@require_role(['Admin', 'SuperAdmin'])
def download_invoice(invoice_id):
    """Download a specific invoice. Requires Admin role."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Validate that the invoice belongs to the current tenant
        if not invoice_id.startswith(f"INV-{tenant_id[:8]}"):
            return jsonify({'error': 'Invoice not found'}), 404
        
        # In a real implementation, this would generate or retrieve a PDF invoice
        # For now, we'll return a placeholder response
        return jsonify({
            'message': 'Invoice download would be implemented here',
            'invoice_id': invoice_id,
            'download_url': f"https://example.com/invoices/{invoice_id}.pdf"
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Download invoice error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@billing_bp.route('/subscription', methods=['GET'])
@jwt_required()
def get_subscription_details():
    """Get subscription details for the current tenant."""
    try:
        tenant_id = get_current_tenant_id()
        
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        billing_plan = None
        if tenant.billing_plan_id:
            billing_plan = BillingPlan.query.filter_by(plan_id=tenant.billing_plan_id).first()
        
        subscription_data = {
            'tenant': tenant.to_dict(),
            'billing_plan': billing_plan.to_dict() if billing_plan else None,
            'subscription_status': 'active',  # Would be tracked in a separate table
            'next_billing_date': (datetime.utcnow().replace(day=1) + timedelta(days=32)).replace(day=1).isoformat(),
            'auto_renew': True  # Would be tracked in a separate table
        }
        
        return jsonify(subscription_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Get subscription error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@billing_bp.route('/subscription/upgrade', methods=['POST'])
@jwt_required()
@require_role(['Admin', 'SuperAdmin'])
def upgrade_subscription():
    """Upgrade subscription to a different billing plan. Requires Admin role."""
    try:
        tenant_id = get_current_tenant_id()
        data = request.get_json()
        
        if not data or not data.get('billing_plan_id'):
            return jsonify({'error': 'billing_plan_id is required'}), 400
        
        # Validate billing plan exists
        new_plan = BillingPlan.query.filter_by(plan_id=data['billing_plan_id']).first()
        if not new_plan:
            return jsonify({'error': 'Invalid billing plan'}), 400
        
        # Update tenant's billing plan
        tenant = Tenant.query.filter_by(tenant_id=tenant_id).first()
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        old_plan_id = tenant.billing_plan_id
        tenant.billing_plan_id = data['billing_plan_id']
        db.session.commit()
        
        return jsonify({
            'message': 'Subscription upgraded successfully',
            'old_plan_id': old_plan_id,
            'new_plan': new_plan.to_dict(),
            'effective_date': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Upgrade subscription error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@billing_bp.route('/usage/export', methods=['POST'])
@jwt_required()
@require_role(['Admin', 'Analyst'])
def export_usage_report():
    """Export usage report for the current tenant."""
    try:
        tenant_id = get_current_tenant_id()
        data = request.get_json()
        
        # Get date range
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        else:
            start_date_obj = (datetime.utcnow() - timedelta(days=30)).date()
        
        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        else:
            end_date_obj = datetime.utcnow().date()
        
        # Get usage data for the period
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        query = query.filter(and_(
            SalesData.sale_date >= start_date_obj,
            SalesData.sale_date <= end_date_obj
        ))
        
        total_records = query.count()
        total_revenue = query.with_entities(func.sum(SalesData.total_price)).scalar() or 0
        
        usage_report = {
            'tenant_id': tenant_id,
            'report_period': {
                'start_date': start_date_obj.isoformat(),
                'end_date': end_date_obj.isoformat()
            },
            'usage_summary': {
                'total_records_processed': total_records,
                'total_revenue_tracked': float(total_revenue),
                'estimated_data_size_gb': round(total_records * 0.001, 3),
                'api_calls_estimated': total_records * 2
            },
            'export_timestamp': datetime.utcnow().isoformat(),
            'export_format': 'json'
        }
        
        # In a real implementation, this would generate a PDF or CSV file
        # and return a download link
        
        return jsonify({
            'message': 'Usage report generated successfully',
            'report': usage_report,
            'download_url': f"/api/billing/reports/usage-{tenant_id[:8]}-{datetime.utcnow().strftime('%Y%m%d')}.json"
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Export usage report error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

