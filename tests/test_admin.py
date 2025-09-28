import pytest
from flask import session
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from database import Database

class TestAdmin:
    @pytest.fixture
    def setup_admin_data(self, init_database):
        """Setup test data for admin tests."""
        # Create admin (if not exists)
        admin = User(
            username='test_admin',
            password=User.hash_password('admin123'),
            role='admin',
            first_name='Admin',
            last_name='Test'
        )
        admin_id = admin.save()

        # Create teacher for assignment tests
        teacher = User(
            username='admin_teacher',
            password=User.hash_password('password'),
            role='teacher',
            first_name='Teacher',
            last_name='ForAdmin'
        )
        teacher_id = teacher.save()

        # Create student for enrollment tests
        student = User(
            username='admin_student',
            password=User.hash_password('password'),
            role='student',
            first_name='Student',
            last_name='ForAdmin'
        )
        student_id = student.save()

        return {
            'admin_id': admin_id,
            'teacher_id': teacher_id,
            'student_id': student_id,
            'username': 'test_admin',
            'password': 'admin123'
        }

    def test_admin_dashboard_access(self, client, setup_admin_data):
        """Test that admin can access admin dashboard."""
        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        response = client.get('/admin/dashboard')
        assert response.status_code == 200
        assert b'Admin Dashboard' in response.data
        assert b'Add New Course' in response.data

    def test_admin_add_course(self, client, setup_admin_data):
        """Test that admin can add new courses."""
        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        response = client.post('/admin/add_course', data={
            'course_code': 'NEW101',
            'course_name': 'New Test Course',
            'description': 'Course added via admin test'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Course added successfully' in response.data
        assert b'NEW101' in response.data

        # Verify course was created in database
        courses = Course.get_all()
        course_codes = [course.course_code for course in courses]
        assert 'NEW101' in course_codes

    def test_admin_assign_teacher(self, client, setup_admin_data):
        """Test that admin can assign teachers to courses."""
        # First create a course
        course = Course(
            course_code='ASSIGN101',
            course_name='Assignment Test Course',
            description='Course for assignment testing',
            created_by=setup_admin_data['admin_id']
        )
        course_id = course.save()

        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        response = client.post('/admin/assign_teacher', data={
            'teacher_id': setup_admin_data['teacher_id'],
            'course_id': course_id
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Teacher assigned successfully' in response.data

        # Verify assignment in database
        result = Database.execute_query(
            "SELECT * FROM teacher_assignments WHERE teacher_id = %s AND course_id = %s",
            (setup_admin_data['teacher_id'], course_id)
        )
        assert len(result) == 1

    def test_admin_enroll_student(self, client, setup_admin_data):
        """Test that admin can enroll students in courses."""
        # First create a course
        course = Course(
            course_code='ENROLL101',
            course_name='Enrollment Test Course',
            description='Course for enrollment testing',
            created_by=setup_admin_data['admin_id']
        )
        course_id = course.save()

        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        response = client.post('/admin/enroll_student', data={
            'student_id': setup_admin_data['student_id'],
            'course_id': course_id
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Student enrolled successfully' in response.data

        # Verify enrollment in database
        result = Database.execute_query(
            "SELECT * FROM enrollments WHERE student_id = %s AND course_id = %s",
            (setup_admin_data['student_id'], course_id)
        )
        assert len(result) == 1

    def test_admin_unauthorized_access(self, client, init_database):
        """Test that non-admin users cannot access admin dashboard."""
        # Create student and try to access admin dashboard
        student = User(
            username='student_admin_test',
            password=User.hash_password('password'),
            role='student',
            first_name='Student',
            last_name='AdminTest'
        )
        student.save()

        client.post('/login', data={
            'username': 'student_admin_test',
            'password': 'password'
        })

        response = client.get('/admin/dashboard', follow_redirects=True)
        # Should redirect or show error
        assert response.status_code == 200
        assert b'Admin Dashboard' not in response.data

    def test_admin_duplicate_course_code(self, client, setup_admin_data):
        """Test that admin cannot create courses with duplicate codes."""
        # Create first course
        course1 = Course(
            course_code='DUPLICATE101',
            course_name='First Course',
            description='First course with this code',
            created_by=setup_admin_data['admin_id']
        )
        course1.save()

        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        # Try to create duplicate course
        response = client.post('/admin/add_course', data={
            'course_code': 'DUPLICATE101',  # Same code
            'course_name': 'Duplicate Course',
            'description': 'Should fail due to duplicate code'
        }, follow_redirects=True)

        # Should show error message
        assert b'Error adding course' in response.data

    def test_admin_view_all_data(self, client, setup_admin_data):
        """Test that admin can view all users and courses."""
        client.post('/login', data={
            'username': setup_admin_data['username'],
            'password': setup_admin_data['password']
        })

        response = client.get('/admin/dashboard')
        
        # Should see all user types
        assert b'admin_teacher' in response.data
        assert b'admin_student' in response.data
        
        # Should see course management sections
        assert b'All Courses' in response.data
        assert b'Assign Teacher to Course' in response.data
        assert b'Enroll Student in Course' in response.data

    def test_admin_session_data(self, client, setup_admin_data):
        """Test that admin session data is set correctly."""
        with client:
            client.post('/login', data={
                'username': setup_admin_data['username'],
                'password': setup_admin_data['password']
            })
            
            assert session['user_id'] == setup_admin_data['admin_id']
            assert session['role'] == 'admin'
            assert session['first_name'] == 'Admin'
            assert session['last_name'] == 'Test'