from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from database import Database

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('auth.login'))
    
    courses = Course.get_all()
    teachers = User.get_all_by_role('teacher')
    students = User.get_all_by_role('student')
    
    return render_template('admin_dashboard.html',
                         courses=courses,
                         teachers=teachers,
                         students=students,
                         user=session)

@admin_bp.route('/admin/add_course', methods=['POST'])
def add_course():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('auth.login'))
    
    course_code = request.form['course_code']
    course_name = request.form['course_name']
    description = request.form.get('description', '')
    
    course = Course(
        course_code=course_code,
        course_name=course_name,
        description=description,
        created_by=session['user_id']
    )
    
    if course.save():
        flash('Course added successfully', 'success')
    else:
        flash('Error adding course', 'error')
    
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/assign_teacher', methods=['POST'])
def assign_teacher():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('auth.login'))
    
    teacher_id = request.form['teacher_id']
    course_id = request.form['course_id']
    
    query = "INSERT INTO teacher_assignments (teacher_id, course_id) VALUES (%s, %s)"
    if Database.execute_query(query, (teacher_id, course_id)):
        flash('Teacher assigned successfully', 'success')
    else:
        flash('Error assigning teacher', 'error')
    
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/enroll_student', methods=['POST'])
def enroll_student():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('auth.login'))
    
    student_id = request.form['student_id']
    course_id = request.form['course_id']
    
    if Enrollment.enroll_student(student_id, course_id):
        flash('Student enrolled successfully', 'success')
    else:
        flash('Error enrolling student', 'error')
    
    return redirect(url_for('admin.dashboard'))