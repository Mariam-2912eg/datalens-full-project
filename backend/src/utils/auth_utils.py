from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt

def require_role(required_roles):
    """Decorator to require specific roles for accessing endpoints."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get('role')
            
            if isinstance(required_roles, str):
                required_roles_list = [required_roles]
            else:
                required_roles_list = required_roles
            
            if user_role not in required_roles_list:
                return jsonify({'error': f'Access denied. Required role: {", ".join(required_roles_list)}'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_current_tenant_id():
    """Get the current user's tenant ID from JWT claims."""
    claims = get_jwt()
    return claims.get('tenant_id')

def get_current_user_id():
    """Get the current user's ID from JWT claims."""
    claims = get_jwt()
    return claims.get('user_id')

def get_current_user_role():
    """Get the current user's role from JWT claims."""
    claims = get_jwt()
    return claims.get('role')

def is_admin():
    """Check if the current user is an admin."""
    role = get_current_user_role()
    return role in ['Admin', 'SuperAdmin']

def is_same_tenant(tenant_id):
    """Check if the provided tenant ID matches the current user's tenant."""
    current_tenant = get_current_tenant_id()
    return current_tenant == tenant_id

