import pytest
from flask import session, json
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import Attendance
from datetime import date

class TestIntegration:
    @pytest.fixture
    def setup_integration_data(self, init_database):
        """Setup comprehensive test data for integration tests."""
        # Create admin
        admin = User(
            username='integration_admin',
            password=User.hash_password('admin123'),
            role='admin',
            first_name='Integration',
            last_name='Admin'
        )
        admin_id = admin.save()

        # Create teacher
        teacher = User(
            username='integration_teacher',
            password=User.hash_password('teacher123'),
            role='teacher',
            first_name='Integration',
            last_name='Teacher'
        )
        teacher_id = teacher.save()

        # Create students
        students = []
        for i in range(2):
            student = User(
                username=f'integration_student{i}',
                password=User.hash_password('student123'),
                role='student',
                first_name=f'Student{i}',
                last_name='Integration'
            )
            student_id = student.save()
            students.append(student_id)

        # Create course
        course = Course(
            course_code='INTEG101',
            course_name='Integration Test Course',
            description='Course for integration testing',
            created_by=admin_id
        )
        course_id = course.save()

        # Assign teacher
        from database import Database
        Database.execute_query(
            "INSERT INTO teacher_assignments (teacher_id, course_id) VALUES (%s, %s)",
            (teacher_id, course_id)
        )

        # Enroll students
        for student_id in students:
            Enrollment.enroll_student(student_id, course_id)

        return {
            'admin_id': admin_id,
            'teacher_id': teacher_id,
            'student_ids': students,
            'course_id': course_id,
            'admin_username': 'integration_admin',
            'teacher_username': 'integration_teacher',
            'student_usernames': [f'integration_student{i}' for i in range(2)]
        }

    def test_complete_workflow(self, client, setup_integration_data):
        """Test complete workflow: admin creates, teacher marks, student views."""
        data = setup_integration_data
        
        # 1. Admin logs in and adds a new course
        client.post('/login', data={
            'username': data['admin_username'],
            'password': 'admin123'
        })

        # Admin adds new course
        client.post('/admin/add_course', data={
            'course_code': 'WORKFLOW101',
            'course_name': 'Workflow Test Course',
            'description': 'Course for workflow testing'
        }, follow_redirects=True)

        # Verify course was added
        response = client.get('/admin/dashboard')
        assert b'WORKFLOW101' in response.data

        # 2. Teacher logs in and marks attendance
        client.get('/logout')  # Logout admin
        client.post('/login', data={
            'username': data['teacher_username'],
            'password': 'teacher123'
        })

        # Teacher accesses course
        response = client.get(f"/teacher/course/{data['course_id']}")
        assert response.status_code == 200

        # Teacher marks attendance for first student
        attendance_data = {
            'course_id': data['course_id'],
            'student_id': data['student_ids'][0],
            'status': 'present',
            'date': date.today().isoformat()
        }

        response = client.post(
            '/teacher/update_attendance',
            data=json.dumps(attendance_data),
            content_type='application/json'
        )
        assert response.status_code == 200
        response_json = json.loads(response.data)
        assert response_json['success'] == True

        # 3. Student logs in and views attendance
        client.get('/logout')  # Logout teacher
        client.post('/login', data={
            'username': data['student_usernames'][0],
            'password': 'student123'
        })

        # Student views dashboard
        response = client.get('/student/dashboard')
        assert response.status_code == 200
        assert b'Integration Test Course' in response.data
        assert b'present' in response.data

    def test_multiple_teachers_students(self, client, setup_integration_data):
        """Test system with multiple teachers and students."""
        data = setup_integration_data
        
        # Login as teacher
        client.post('/login', data={
            'username': data['teacher_username'],
            'password': 'teacher123'
        })

        # Mark attendance for all students
        for student_id in data['student_ids']:
            attendance_data = {
                'course_id': data['course_id'],
                'student_id': student_id,
                'status': 'present',
                'date': date.today().isoformat()
            }

            response = client.post(
                '/teacher/update_attendance',
                data=json.dumps(attendance_data),
                content_type='application/json'
            )
            assert response.status_code == 200

        # Verify all students have attendance
        attendance = Attendance.get_course_attendance_for_date(
            data['course_id'], date.today()
        )
        assert len(attendance) == len(data['student_ids'])
        
        for student_id in data['student_ids']:
            assert student_id in attendance
            assert attendance[student_id] == 'present'

    def test_concurrent_operations(self, client, setup_integration_data):
        """Test that system handles multiple operations correctly."""
        data = setup_integration_data
        
        # Simulate multiple quick operations
        client.post('/login', data={
            'username': data['teacher_username'],
            'password': 'teacher123'
        })

        # Rapid attendance updates
        for status in ['present', 'absent', 'late']:
            for student_id in data['student_ids']:
                attendance_data = {
                    'course_id': data['course_id'],
                    'student_id': student_id,
                    'status': status,
                    'date': date.today().isoformat()
                }

                response = client.post(
                    '/teacher/update_attendance',
                    data=json.dumps(attendance_data),
                    content_type='application/json'
                )
                assert response.status_code == 200

        # Final state should be 'late' for all students
        attendance = Attendance.get_course_attendance_for_date(
            data['course_id'], date.today()
        )
        
        for student_id in data['student_ids']:
            assert student_id in attendance
            assert attendance[student_id] == 'late'