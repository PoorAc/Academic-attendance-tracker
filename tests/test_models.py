import pytest
from models.user import User
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import Attendance
from datetime import date, timedelta

class TestUserModel:
    def test_create_user(self, init_database):
        """Test creating a new user."""
        user = User(
            username='model_test_user',
            password=User.hash_password('model_test_pass'),
            role='student',
            first_name='Model',
            last_name='Test',
            email='model@test.edu'
        )
        user_id = user.save()
        
        assert user_id is not None
        assert user.id == user_id
        
        # Verify user can be retrieved
        retrieved_user = User.get_by_id(user_id)
        assert retrieved_user.username == 'model_test_user'
        assert retrieved_user.first_name == 'Model'
        assert retrieved_user.role == 'student'

    def test_user_password_hashing(self):
        """Test password hashing and verification."""
        password = 'test_password_123'
        hashed = User.hash_password(password)
        
        # Should be different from original
        assert hashed != password
        # Should verify correctly
        assert User.check_password(password, hashed)
        # Should fail with wrong password
        assert not User.check_password('wrong_password', hashed)

    def test_get_user_by_username(self, init_database):
        """Test retrieving user by username."""
        user = User(
            username='unique_username',
            password=User.hash_password('password'),
            role='teacher',
            first_name='Unique',
            last_name='User'
        )
        user.save()
        
        retrieved_user = User.get_by_username('unique_username')
        assert retrieved_user is not None
        assert retrieved_user.first_name == 'Unique'
        assert retrieved_user.role == 'teacher'

    def test_get_users_by_role(self, init_database):
        """Test retrieving users by role."""
        # Create multiple students
        for i in range(3):
            user = User(
                username=f'student_{i}',
                password=User.hash_password('password'),
                role='student',
                first_name=f'Student{i}',
                last_name='Test'
            )
            user.save()
        
        students = User.get_all_by_role('student')
        assert len(students) >= 3
        
        for student in students:
            assert student.role == 'student'

    def test_update_user(self, init_database):
        """Test updating user information."""
        user = User(
            username='update_test',
            password=User.hash_password('password'),
            role='student',
            first_name='Original',
            last_name='Name'
        )
        user_id = user.save()
        
        # Update user
        user.first_name = 'Updated'
        user.last_name = 'Name'
        user.save()
        
        # Verify update
        updated_user = User.get_by_id(user_id)
        assert updated_user.first_name == 'Updated'

class TestCourseModel:
    def test_create_course(self, init_database):
        """Test creating a new course."""
        course = Course(
            course_code='MODEL101',
            course_name='Model Test Course',
            description='Course for model testing',
            created_by=1
        )
        course_id = course.save()
        
        assert course_id is not None
        assert course.id == course_id
        
        # Verify course can be retrieved
        retrieved_course = Course.get_by_id(course_id)
        assert retrieved_course.course_code == 'MODEL101'
        assert retrieved_course.course_name == 'Model Test Course'

    def test_get_all_courses(self, init_database):
        """Test retrieving all courses."""
        # Create multiple courses
        for i in range(3):
            course = Course(
                course_code=f'COURSE{i}',
                course_name=f'Test Course {i}',
                description=f'Description {i}',
                created_by=1
            )
            course.save()
        
        courses = Course.get_all()
        assert len(courses) >= 3
        
        course_codes = [course.course_code for course in courses]
        assert 'COURSE0' in course_codes
        assert 'COURSE1' in course_codes
        assert 'COURSE2' in course_codes

    def test_delete_course(self, init_database):
        """Test deleting a course."""
        course = Course(
            course_code='DELETE101',
            course_name='Course to Delete',
            description='This course will be deleted',
            created_by=1
        )
        course_id = course.save()
        
        # Verify course exists
        assert Course.get_by_id(course_id) is not None
        
        # Delete course
        course.delete()
        
        # Verify course is deleted
        assert Course.get_by_id(course_id) is None

class TestAttendanceModel:
    @pytest.fixture
    def setup_attendance_data(self, init_database):
        """Setup data for attendance tests."""
        student = User(
            username='attendance_student',
            password=User.hash_password('password'),
            role='student',
            first_name='Attendance',
            last_name='Student'
        )
        student_id = student.save()

        course = Course(
            course_code='ATTEND101',
            course_name='Attendance Test Course',
            description='Course for attendance testing',
            created_by=1
        )
        course_id = course.save()

        Enrollment.enroll_student(student_id, course_id)

        return {
            'student_id': student_id,
            'course_id': course_id
        }

    def test_mark_attendance(self, setup_attendance_data):
        """Test marking attendance."""
        result = Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            date.today(),
            'present',
            1  # marked_by user_id
        )
        
        assert result is not None
        
        # Verify attendance was recorded
        attendance = Attendance.get_student_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id']
        )
        
        assert len(attendance) == 1
        assert attendance[0].status == 'present'

    def test_update_attendance(self, setup_attendance_data):
        """Test updating existing attendance."""
        # Mark initial attendance
        Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            date.today(),
            'absent',
            1
        )
        
        # Update attendance
        Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            date.today(),
            'present',  # Change from absent to present
            1
        )
        
        # Verify update
        attendance = Attendance.get_student_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id']
        )
        
        assert len(attendance) == 1
        assert attendance[0].status == 'present'

    def test_attendance_stats(self, setup_attendance_data):
        """Test attendance statistics calculation."""
        # Add multiple attendance records
        today = date.today()
        Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            today,
            'present',
            1
        )
        Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            today - timedelta(days=1),
            'absent',
            1
        )
        Attendance.mark_attendance(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id'],
            today - timedelta(days=2),
            'present',
            1
        )
        
        stats = Attendance.get_attendance_stats(
            setup_attendance_data['student_id'],
            setup_attendance_data['course_id']
        )
        
        assert stats['present'] == 2
        assert stats['absent'] == 1