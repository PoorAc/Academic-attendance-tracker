import pytest
from flask import session
from models.user import User

class TestAuth:
    def test_login_page(self, client):
        """Test that login page loads correctly."""
        response = client.get('/login')
        assert response.status_code == 200
        assert b'Login' in response.data
        assert b'username' in response.data
        assert b'password' in response.data

    def test_successful_login(self, client, init_database):
        """Test successful user login."""
        # First, create a test user
        user = User(
            username='testuser',
            password=User.hash_password('testpass'),
            role='student',
            first_name='Test',
            last_name='User',
            email='test@school.edu'
        )
        user.save()

        response = client.post('/login', data={
            'username': 'testuser',
            'password': 'testpass'
        }, follow_redirects=True)

        assert response.status_code == 200
        # Should redirect to student dashboard
        assert b'Student Dashboard' in response.data

    def test_failed_login(self, client):
        """Test failed login with incorrect credentials."""
        response = client.post('/login', data={
            'username': 'nonexistent',
            'password': 'wrongpassword'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'Invalid username or password' in response.data

    def test_login_required_pages(self, client):
        """Test that protected pages redirect to login when not authenticated."""
        protected_routes = [
            '/student/dashboard',
            '/teacher/dashboard',
            '/admin/dashboard',
            '/teacher/course/1'
        ]

        for route in protected_routes:
            response = client.get(route, follow_redirects=True)
            assert b'Login' in response.data
            assert response.status_code == 200

    def test_logout(self, client, auth):
        """Test user logout functionality."""
        # Login first
        auth.login('admin', 'admin123')
        
        # Check that we're logged in
        with client:
            client.get('/')
            assert session.get('user_id') is not None

        # Logout
        response = client.get('/logout', follow_redirects=True)
        assert response.status_code == 200
        assert b'You have been logged out' in response.data

    def test_role_based_redirect(self, client, init_database):
        """Test that users are redirected to appropriate dashboard based on role."""
        # Test student redirect
        student = User(
            username='student_test',
            password=User.hash_password('password'),
            role='student',
            first_name='Student',
            last_name='Test'
        )
        student.save()

        response = client.post('/login', data={
            'username': 'student_test',
            'password': 'password'
        }, follow_redirects=True)

        assert b'Student Dashboard' in response.data

    def test_invalid_password(self, client, init_database):
        """Test login with invalid password."""
        user = User(
            username='testuser2',
            password=User.hash_password('correctpassword'),
            role='teacher',
            first_name='Test',
            last_name='User2'
        )
        user.save()

        response = client.post('/login', data={
            'username': 'testuser2',
            'password': 'wrongpassword'
        }, follow_redirects=True)

        assert b'Invalid username or password' in response.data

    def test_empty_credentials(self, client):
        """Test login with empty credentials."""
        response = client.post('/login', data={
            'username': '',
            'password': ''
        })

        assert response.status_code == 200
        # Form validation should show errors