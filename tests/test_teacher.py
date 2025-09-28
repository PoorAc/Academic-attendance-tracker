import pytest
from flask import session, json
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import Attendance
from datetime import date

class TestTeacher:
    @pytest.fixture
    def setup_teacher_data(self, init_database):
        """Setup test data for teacher tests."""
        # Create teacher
        teacher = User(
            username='test_teacher',
            password=User.hash_password('teacher123'),
            role='teacher',
            first_name='Jane',
            last_name='Teacher',
            email='jane.teacher@school.edu'
        )
        teacher_id = teacher.save()

        # Create student
        student = User(
            username='teacher_student',
            password=User.hash_password('password'),
            role='student',
            first_name='Student',
            last_name='ForTeacher'
        )
        student_id = student.save()

        # Create course
        course = Course(
            course_code='TEACH101',
            course_name='Teacher Test Course',
            description='Course for teacher testing',
            created_by=1
        )
        course_id = course.save()

        # Assign teacher to course
        from database import Database
        Database.execute_query(
            "INSERT INTO teacher_assignments (teacher_id, course_id) VALUES (%s, %s)",
            (teacher_id, course_id)
        )

        # Enroll student
        Enrollment.enroll_student(student_id, course_id)

        return {
            'teacher_id': teacher_id,
            'student_id': student_id,
            'course_id': course_id,
            'username': 'test_teacher',
            'password': 'teacher123'
        }

    def test_teacher_dashboard_access(self, client, setup_teacher_data):
        """Test that teacher can access their dashboard."""
        client.post('/login', data={
            'username': setup_teacher_data['username'],
            'password': setup_teacher_data['password']
        })

        response = client.get('/teacher/dashboard')
        assert response.status_code == 200
        assert b'Teacher Dashboard' in response.data
        assert b'TEACH101' in response.data

    def test_teacher_course_view(self, client, setup_teacher_data):
        """Test that teacher can view course details."""
        client.post('/login', data={
            'username': setup_teacher_data['username'],
            'password': setup_teacher_data['password']
        })

        response = client.get(f"/teacher/course/{setup_teacher_data['course_id']}")
        assert response.status_code == 200
        assert b'Teacher Test Course' in response.data
        assert b'Student ForTeacher' in response.data

    def test_teacher_update_attendance(self, client, setup_teacher_data):
        """Test that teacher can update student attendance."""
        client.post('/login', data={
            'username': setup_teacher_data['username'],
            'password': setup_teacher_data['password']
        })

        data = {
            'course_id': setup_teacher_data['course_id'],
            'student_id': setup_teacher_data['student_id'],
            'status': 'present',
            'date': date.today().isoformat()
        }

        response = client.post(
            '/teacher/update_attendance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] == True

        # Verify attendance was recorded
        attendance = Attendance.get_course_attendance_for_date(
            setup_teacher_data['course_id'], 
            date.today()
        )
        assert setup_teacher_data['student_id'] in attendance
        assert attendance[setup_teacher_data['student_id']] == 'present'

    def test_teacher_unauthorized_course_access(self, client, setup_teacher_data):
        """Test that teacher cannot access unassigned courses."""
        # Create another course not assigned to this teacher
        other_course = Course(
            course_code='OTHER101',
            course_name='Other Course',
            description='Not assigned to teacher',
            created_by=1
        )
        other_course_id = other_course.save()

        client.post('/login', data={
            'username': setup_teacher_data['username'],
            'password': setup_teacher_data['password']
        })

        response = client.get(f"/teacher/course/{other_course_id}", follow_redirects=True)
        # Should redirect with error message
        assert b'not assigned to this course' in response.data.lower()

    def test_teacher_no_courses(self, client, init_database):
        """Test teacher with no assigned courses."""
        teacher = User(
            username='lonely_teacher',
            password=User.hash_password('password'),
            role='teacher',
            first_name='Lonely',
            last_name='Teacher'
        )
        teacher.save()

        client.post('/login', data={
            'username': 'lonely_teacher',
            'password': 'password'
        })

        response = client.get('/teacher/dashboard')
        assert response.status_code == 200
        assert b'No Courses Assigned' in response.data

    def test_attendance_multiple_statuses(self, client, setup_teacher_data):
        """Test updating attendance with different statuses."""
        client.post('/login', data={
            'username': setup_teacher_data['username'],
            'password': setup_teacher_data['password']
        })

        statuses = ['present', 'absent', 'late']
        
        for status in statuses:
            data = {
                'course_id': setup_teacher_data['course_id'],
                'student_id': setup_teacher_data['student_id'],
                'status': status,
                'date': date.today().isoformat()
            }

            response = client.post(
                '/teacher/update_attendance',
                data=json.dumps(data),
                content_type='application/json'
            )

            assert response.status_code == 200
            response_data = json.loads(response.data)
            assert response_data['success'] == True

    def test_teacher_session_data(self, client, setup_teacher_data):
        """Test that teacher session data is set correctly."""
        with client:
            client.post('/login', data={
                'username': setup_teacher_data['username'],
                'password': setup_teacher_data['password']
            })
            
            assert session['user_id'] == setup_teacher_data['teacher_id']
            assert session['role'] == 'teacher'
            assert session['first_name'] == 'Jane'
            assert session['last_name'] == 'Teacher'