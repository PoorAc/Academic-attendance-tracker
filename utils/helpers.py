from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page', 'error')
                return redirect(url_for('auth.login'))
            if session['role'] != role:
                flash('You do not have permission to access this page', 'error')
                return redirect(url_for(f"{session['role']}.dashboard"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def calculate_attendance_percentage(attendance_records):
    if not attendance_records:
        return 0
    
    present_count = sum(1 for record in attendance_records if record.status == 'present')
    total_count = len(attendance_records)
    
    return (present_count / total_count) * 100 if total_count > 0 else 0