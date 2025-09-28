from flask import Blueprint, render_template, session, redirect, url_for
from models.course import Course
from models.attendance import Attendance

student_bp = Blueprint('student', __name__)

@student_bp.route('/student/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'student':
        return redirect(url_for('auth.login'))
    
    student_id = session['user_id']
    courses = Course.get_by_student(student_id)
    
    attendance_data = {}
    for course in courses:
        attendance_records = Attendance.get_student_attendance(student_id, course.id)
        attendance_data[course.id] = attendance_records
    
    return render_template('student_dashboard.html', 
                         courses=courses, 
                         attendance_data=attendance_data,
                         user=session)