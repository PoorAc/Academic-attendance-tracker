from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import Attendance
from datetime import date

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teacher/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'teacher':
        return redirect(url_for('auth.login'))
    
    teacher_id = session['user_id']
    courses = Course.get_by_teacher(teacher_id)
    
    return render_template('teacher_dashboard.html', 
                         courses=courses,
                         user=session)

@teacher_bp.route('/teacher/course/<int:course_id>')
def course_view(course_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        return redirect(url_for('auth.login'))
    
    # Verify teacher is assigned to this course
    courses = Course.get_by_teacher(session['user_id'])
    course = next((c for c in courses if c.id == course_id), None)
    
    if not course:
        flash('You are not assigned to this course', 'error')
        return redirect(url_for('teacher.dashboard'))
    
    students = Enrollment.get_students_in_course(course_id)
    today_attendance = Attendance.get_course_attendance_for_date(course_id, date.today())
    
    return render_template('teacher_course.html',
                         course=course,
                         students=students,
                         today_attendance=today_attendance,
                         today=date.today(),
                         user=session)

@teacher_bp.route('/teacher/update_attendance', methods=['POST'])
def update_attendance():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    data = request.get_json()
    course_id = data['course_id']
    student_id = data['student_id']
    status = data['status']
    attendance_date = data.get('date', date.today().isoformat())
    
    success = Attendance.mark_attendance(
        student_id, course_id, attendance_date, status, session['user_id']
    )
    
    if success:
        return jsonify({'success': True, 'message': 'Attendance updated successfully'})
    else:
        return jsonify({'success': False, 'message': 'Error updating attendance'})