from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required
from src.models.user import db
from src.utils.auth_utils import get_current_tenant_id, get_current_user_id
from datetime import datetime
import uuid

notifications_bp = Blueprint('notifications', __name__)

# In-memory storage for notifications (in production, use a database table)
notifications_store = {}

class Notification:
    def __init__(self, user_id, message, notification_type='info'):
        self.notification_id = str(uuid.uuid4())
        self.user_id = user_id
        self.message = message
        self.type = notification_type
        self.created_at = datetime.utcnow()
        self.is_read = False
    
    def to_dict(self):
        return {
            'notification_id': self.notification_id,
            'message': self.message,
            'type': self.type,
            'created_at': self.created_at.isoformat(),
            'is_read': self.is_read
        }

def create_notification(user_id, message, notification_type='info'):
    """Create a new notification for a user."""
    notification = Notification(user_id, message, notification_type)
    
    if user_id not in notifications_store:
        notifications_store[user_id] = []
    
    notifications_store[user_id].append(notification)
    
    # Keep only the last 50 notifications per user
    if len(notifications_store[user_id]) > 50:
        notifications_store[user_id] = notifications_store[user_id][-50:]
    
    return notification

@notifications_bp.route('/', methods=['GET'])
@jwt_required()
def get_notifications():
    """Get notifications for the authenticated user."""
    try:
        user_id = get_current_user_id()
        
        # Get query parameters
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        limit = min(request.args.get('limit', 20, type=int), 100)  # Max 100 notifications
        
        # Get user notifications
        user_notifications = notifications_store.get(user_id, [])
        
        # Filter unread if requested
        if unread_only:
            user_notifications = [n for n in user_notifications if not n.is_read]
        
        # Sort by created_at descending and limit
        user_notifications.sort(key=lambda x: x.created_at, reverse=True)
        user_notifications = user_notifications[:limit]
        
        notifications_data = [notification.to_dict() for notification in user_notifications]
        
        return jsonify(notifications_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Get notifications error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@notifications_bp.route('/<notification_id>/read', methods=['PUT'])
@jwt_required()
def mark_notification_read(notification_id):
    """Mark a specific notification as read."""
    try:
        user_id = get_current_user_id()
        
        # Find the notification
        user_notifications = notifications_store.get(user_id, [])
        notification = None
        
        for n in user_notifications:
            if n.notification_id == notification_id:
                notification = n
                break
        
        if not notification:
            return jsonify({'error': 'Notification not found'}), 404
        
        # Mark as read
        notification.is_read = True
        
        return '', 204
        
    except Exception as e:
        current_app.logger.error(f"Mark notification read error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@notifications_bp.route('/mark-all-read', methods=['PUT'])
@jwt_required()
def mark_all_notifications_read():
    """Mark all notifications as read for the authenticated user."""
    try:
        user_id = get_current_user_id()
        
        # Mark all notifications as read
        user_notifications = notifications_store.get(user_id, [])
        for notification in user_notifications:
            notification.is_read = True
        
        return jsonify({'message': 'All notifications marked as read'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Mark all notifications read error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@notifications_bp.route('/count', methods=['GET'])
@jwt_required()
def get_notification_count():
    """Get notification counts for the authenticated user."""
    try:
        user_id = get_current_user_id()
        
        user_notifications = notifications_store.get(user_id, [])
        
        total_count = len(user_notifications)
        unread_count = len([n for n in user_notifications if not n.is_read])
        
        return jsonify({
            'total_count': total_count,
            'unread_count': unread_count
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Get notification count error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# Utility functions for creating system notifications

def notify_data_upload_complete(user_id, records_count):
    """Notify user that data upload is complete."""
    message = f"Data upload completed successfully. {records_count} records processed."
    create_notification(user_id, message, 'success')

def notify_data_upload_failed(user_id, error_message):
    """Notify user that data upload failed."""
    message = f"Data upload failed: {error_message}"
    create_notification(user_id, message, 'error')

def notify_usage_limit_warning(user_id, usage_type, current_usage, limit):
    """Notify user about approaching usage limits."""
    percentage = (current_usage / limit) * 100
    message = f"Warning: You've used {percentage:.1f}% of your {usage_type} limit ({current_usage}/{limit})."
    create_notification(user_id, message, 'warning')

def notify_billing_plan_changed(user_id, old_plan, new_plan):
    """Notify user about billing plan changes."""
    message = f"Your billing plan has been changed from {old_plan} to {new_plan}."
    create_notification(user_id, message, 'info')

def notify_system_maintenance(user_id, maintenance_time):
    """Notify user about scheduled system maintenance."""
    message = f"Scheduled system maintenance on {maintenance_time}. Some features may be temporarily unavailable."
    create_notification(user_id, message, 'info')

# Initialize some sample notifications for testing
def initialize_sample_notifications():
    """Initialize sample notifications for testing purposes."""
    # This would typically be called during application startup or user registration
    pass

