from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required
from sqlalchemy import func, and_, extract
from src.models.sales_data import SalesData, db
from src.utils.auth_utils import get_current_tenant_id
from datetime import datetime, timedelta
from decimal import Decimal

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_dashboard_summary():
    """Get high-level sales summary for the authenticated tenant."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Build base query
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        
        # Apply date filters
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
        
        # Calculate summary metrics
        summary_data = query.with_entities(
            func.sum(SalesData.total_price).label('total_revenue'),
            func.count(SalesData.record_id).label('total_sales'),
            func.avg(SalesData.total_price).label('average_sale_value')
        ).first()
        
        total_revenue = float(summary_data.total_revenue) if summary_data.total_revenue else 0
        total_sales = summary_data.total_sales or 0
        average_sale_value = float(summary_data.average_sale_value) if summary_data.average_sale_value else 0
        
        # Get top products by revenue
        top_products = query.with_entities(
            SalesData.product_id,
            func.sum(SalesData.total_price).label('revenue')
        ).group_by(SalesData.product_id)\
         .order_by(func.sum(SalesData.total_price).desc())\
         .limit(10).all()
        
        top_products_data = [
            {
                'product_id': product.product_id,
                'revenue': float(product.revenue) if product.revenue else 0
            }
            for product in top_products
        ]
        
        # Get sales by region
        sales_by_region = query.with_entities(
            SalesData.region,
            func.sum(SalesData.total_price).label('revenue')
        ).group_by(SalesData.region)\
         .order_by(func.sum(SalesData.total_price).desc())\
         .all()
        
        sales_by_region_data = [
            {
                'region': region.region or 'Unknown',
                'revenue': float(region.revenue) if region.revenue else 0
            }
            for region in sales_by_region
        ]
        
        return jsonify({
            'total_revenue': total_revenue,
            'total_sales': total_sales,
            'average_sale_value': round(average_sale_value, 2),
            'top_products': top_products_data,
            'sales_by_region': sales_by_region_data
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Dashboard summary error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@analytics_bp.route('/trends', methods=['GET'])
@jwt_required()
def get_sales_trends():
    """Get sales trend data over time."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get query parameters
        interval = request.args.get('interval', 'daily')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Validate interval
        valid_intervals = ['daily', 'weekly', 'monthly']
        if interval not in valid_intervals:
            return jsonify({'error': f'Invalid interval. Must be one of: {", ".join(valid_intervals)}'}), 400
        
        # Build base query
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        
        # Apply date filters
        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date >= start_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        else:
            # Default to last 30 days if no start date provided
            start_date_obj = (datetime.now() - timedelta(days=30)).date()
            query = query.filter(SalesData.sale_date >= start_date_obj)
        
        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date <= end_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        # Group by interval
        if interval == 'daily':
            trends = query.with_entities(
                SalesData.sale_date.label('date'),
                func.sum(SalesData.total_price).label('revenue'),
                func.count(SalesData.record_id).label('sales_count')
            ).group_by(SalesData.sale_date)\
             .order_by(SalesData.sale_date).all()
            
            trends_data = [
                {
                    'date': trend.date.isoformat(),
                    'revenue': float(trend.revenue) if trend.revenue else 0,
                    'sales_count': trend.sales_count
                }
                for trend in trends
            ]
            
        elif interval == 'weekly':
            # Group by week (year-week)
            trends = query.with_entities(
                extract('year', SalesData.sale_date).label('year'),
                extract('week', SalesData.sale_date).label('week'),
                func.sum(SalesData.total_price).label('revenue'),
                func.count(SalesData.record_id).label('sales_count')
            ).group_by(
                extract('year', SalesData.sale_date),
                extract('week', SalesData.sale_date)
            ).order_by(
                extract('year', SalesData.sale_date),
                extract('week', SalesData.sale_date)
            ).all()
            
            trends_data = [
                {
                    'date': f"{int(trend.year)}-W{int(trend.week):02d}",
                    'revenue': float(trend.revenue) if trend.revenue else 0,
                    'sales_count': trend.sales_count
                }
                for trend in trends
            ]
            
        elif interval == 'monthly':
            # Group by month (year-month)
            trends = query.with_entities(
                extract('year', SalesData.sale_date).label('year'),
                extract('month', SalesData.sale_date).label('month'),
                func.sum(SalesData.total_price).label('revenue'),
                func.count(SalesData.record_id).label('sales_count')
            ).group_by(
                extract('year', SalesData.sale_date),
                extract('month', SalesData.sale_date)
            ).order_by(
                extract('year', SalesData.sale_date),
                extract('month', SalesData.sale_date)
            ).all()
            
            trends_data = [
                {
                    'date': f"{int(trend.year)}-{int(trend.month):02d}",
                    'revenue': float(trend.revenue) if trend.revenue else 0,
                    'sales_count': trend.sales_count
                }
                for trend in trends
            ]
        
        return jsonify(trends_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Sales trends error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@analytics_bp.route('/products', methods=['GET'])
@jwt_required()
def get_product_performance():
    """Get performance metrics for products."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get query parameters
        category = request.args.get('category')
        limit = min(request.args.get('limit', 10, type=int), 100)  # Max 100 products
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Build base query
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        
        # Apply filters
        if category:
            query = query.filter(SalesData.product_category.ilike(f'%{category}%'))
        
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
        
        # Get product performance
        products = query.with_entities(
            SalesData.product_id,
            SalesData.product_category,
            func.sum(SalesData.total_price).label('total_revenue'),
            func.sum(SalesData.quantity).label('total_quantity_sold'),
            func.count(SalesData.record_id).label('total_transactions'),
            func.avg(SalesData.unit_price).label('average_unit_price')
        ).group_by(SalesData.product_id, SalesData.product_category)\
         .order_by(func.sum(SalesData.total_price).desc())\
         .limit(limit).all()
        
        products_data = [
            {
                'product_id': product.product_id,
                'product_category': product.product_category,
                'total_revenue': float(product.total_revenue) if product.total_revenue else 0,
                'total_quantity_sold': product.total_quantity_sold or 0,
                'total_transactions': product.total_transactions or 0,
                'average_unit_price': float(product.average_unit_price) if product.average_unit_price else 0
            }
            for product in products
        ]
        
        return jsonify(products_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Product performance error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@analytics_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_category_performance():
    """Get performance metrics by product category."""
    try:
        tenant_id = get_current_tenant_id()
        
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Build base query
        query = SalesData.query.filter_by(tenant_id=tenant_id)
        
        # Apply date filters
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
        
        # Get category performance
        categories = query.with_entities(
            SalesData.product_category,
            func.sum(SalesData.total_price).label('total_revenue'),
            func.sum(SalesData.quantity).label('total_quantity_sold'),
            func.count(SalesData.record_id).label('total_transactions'),
            func.avg(SalesData.unit_price).label('average_unit_price')
        ).group_by(SalesData.product_category)\
         .order_by(func.sum(SalesData.total_price).desc())\
         .all()
        
        categories_data = [
            {
                'product_category': category.product_category or 'Uncategorized',
                'total_revenue': float(category.total_revenue) if category.total_revenue else 0,
                'total_quantity_sold': category.total_quantity_sold or 0,
                'total_transactions': category.total_transactions or 0,
                'average_unit_price': float(category.average_unit_price) if category.average_unit_price else 0
            }
            for category in categories
        ]
        
        return jsonify(categories_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Category performance error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

