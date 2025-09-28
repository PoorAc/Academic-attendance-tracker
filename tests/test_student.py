import pytest
from flask import session
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import Attendance
from datetime import date, timedelta

class TestStudent:
    @pytest.fixture
    def setup_student_data(self, init_database):
        """Setup test data for student tests."""
        # Create student
        student = User(
            username='test_student',
            password=User.hash_password('student123'),
            role='student',
            first_name='John',
            last_name='Student',
            email='john.student@school.edu'
        )
        student_id = student.save()

        # Create course
        course = Course(
            course_code='TEST101',
            course_name='Test Course',
            description='Test Course Description',
            created_by=1
        )
        course_id = course.save()

        # Enroll student
        Enrollment.enroll_student(student_id, course_id)

        # Add some attendance records
        today = date.today()
        Attendance.mark_attendance(student_id, course_id, today, 'present', 1)
        Attendance.mark_attendance(student_id, course_id, today - timedelta(days=1), 'absent', 1)
        Attendance.mark_attendance(student_id, course_id, today - timedelta(days=2), 'present', 1)

        return {
            'student_id': student_id,
            'course_id': course_id,
            'username': 'test_student',
            'password': 'student123'
        }

    def test_student_dashboard_access(self, client, setup_student_data):
        """Test that student can access their dashboard."""
        # Login as student
        client.post('/login', data={
            'username': setup_student_data['username'],
            'password': setup_student_data['password']
        })

        response = client.get('/student/dashboard')
        assert response.status_code == 200
        assert b'Student Dashboard' in response.data
        assert b'Test Course' in response.data

    def test_student_courses_display(self, client, setup_student_data):
        """Test that student sees their enrolled courses."""
        client.post('/login', data={
            'username': setup_student_data['username'],
            'password': setup_student_data['password']
        })

        response = client.get('/student/dashboard')
        assert b'TEST101' in response.data
        assert b'Test Course' in response.data
        assert b'Test Course Description' in response.data

    def test_student_attendance_display(self, client, setup_student_data):
        """Test that student sees their attendance records."""
        client.post('/login', data={
            'username': setup_student_data['username'],
            'password': setup_student_data['password']
        })

        response = client.get('/student/dashboard')
        assert b'present' in response.data
        assert b'absent' in response.data
        assert b'Attendance Rate' in response.data

    def test_student_no_courses(self, client, init_database):
        """Test student with no enrolled courses."""
        # Create student with no courses
        student = User(
            username='lonely_student',
            password=User.hash_password('password'),
            role='student',
            first_name='Lonely',
            last_name='Student'
        )
        student.save()

        client.post('/login', data={
            'username': 'lonely_student',
            'password': 'password'
        })

        response = client.get('/student/dashboard')
        assert response.status_code == 200
        assert b'No Courses Enrolled' in response.data

    def test_student_attendance_calculation(self, client, setup_student_data):
        """Test attendance percentage calculation."""
        client.post('/login', data={
            'username': setup_student_data['username'],
            'password': setup_student_data['password']
        })

        response = client.get('/student/dashboard')
        # Should have 2 present out of 3 total (66.7%)
        assert b'66.7%' in response.data or b'67%' in response.data

    def test_unauthorized_student_access(self, client):
        """Test that non-student users cannot access student dashboard."""
        # Try to access without login
        response = client.get('/student/dashboard', follow_redirects=True)
        assert b'Login' in response.data

        # Create teacher and try to access student dashboard
        teacher = User(
            username='teacher_test',
            password=User.hash_password('password'),
            role='teacher',
            first_name='Teacher',
            last_name='Test'
        )
        teacher.save()

        client.post('/login', data={
            'username': 'teacher_test',
            'password': 'password'
        })

        response = client.get('/student/dashboard', follow_redirects=True)
        # Should redirect to teacher dashboard or show error
        assert response.status_code == 200
        assert b'Student Dashboard' not in response.data

    def test_student_session_data(self, client, setup_student_data):
        """Test that student session data is set correctly."""
        with client:
            client.post('/login', data={
                'username': setup_student_data['username'],
                'password': setup_student_data['password']
            })
            
            assert session['user_id'] == setup_student_data['student_id']
            assert session['role'] == 'student'
            assert session['first_name'] == 'John'
            assert session['last_name'] == 'Student'