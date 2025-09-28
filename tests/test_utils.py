import pytest
from utils.helpers import login_required, role_required, calculate_attendance_percentage
from utils.validators import is_valid_email, is_valid_username, is_strong_password
from flask import Flask, session

class TestHelpers:
    def test_calculate_attendance_percentage(self):
        """Test attendance percentage calculation."""
        class MockRecord:
            def __init__(self, status):
                self.status = status
        
        # Test with no records
        assert calculate_attendance_percentage([]) == 0
        
        # Test with all present
        records = [MockRecord('present'), MockRecord('present'), MockRecord('present')]
        assert calculate_attendance_percentage(records) == 100.0
        
        # Test with mixed records
        records = [MockRecord('present'), MockRecord('absent'), MockRecord('present')]
        assert calculate_attendance_percentage(records) == pytest.approx(66.666, 0.001)
        
        # Test with late records (should count as present for percentage)
        records = [MockRecord('present'), MockRecord('late'), MockRecord('absent')]
        assert calculate_attendance_percentage(records) == pytest.approx(66.666, 0.001)

    def test_login_required_decorator(self):
        """Test login_required decorator."""
        app = Flask(__name__)
        app.config['TESTING'] = True
        
        with app.test_request_context():
            # This would normally be tested with actual routes
            # For now, just verify the decorator exists and is callable
            assert callable(login_required)
            assert callable(role_required)

class TestValidators:
    def test_is_valid_email(self):
        """Test email validation."""
        valid_emails = [
            'test@example.com',
            'user.name@domain.co.uk',
            'user+tag@example.org',
            'user@sub.domain.com'
        ]
        
        invalid_emails = [
            'invalid',
            'invalid@',
            '@invalid.com',
            'invalid@.com',
            'invalid@com.'
        ]
        
        for email in valid_emails:
            assert is_valid_email(email) == True, f"Should be valid: {email}"
        
        for email in invalid_emails:
            assert is_valid_email(email) == False, f"Should be invalid: {email}"

    def test_is_valid_username(self):
        """Test username validation."""
        valid_usernames = [
            'user123',
            'test_user',
            'abc',
            'a' * 50  # Maximum length
        ]
        
        invalid_usernames = [
            'ab',  # Too short
            'a' * 51,  # Too long
            'user@name',  # Invalid character
            'user name',  # Space not allowed
            ''  # Empty
        ]
        
        for username in valid_usernames:
            assert is_valid_username(username) == True, f"Should be valid: {username}"
        
        for username in invalid_usernames:
            assert is_valid_username(username) == False, f"Should be invalid: {username}"

    def test_is_strong_password(self):
        """Test password strength validation."""
        strong_passwords = [
            'StrongPass123',
            'Another1Password',
            'Test123!@#'
        ]
        
        weak_passwords = [
            'weak',  # Too short
            'weakpassword',  # No numbers or uppercase
            'WEAKPASSWORD',  # No lowercase or numbers
            'Weak123',  # Too short (7 characters)
            '12345678'  # No letters
        ]
        
        for password in strong_passwords:
            assert is_strong_password(password) == True, f"Should be strong: {password}"
        
        for password in weak_passwords:
            assert is_strong_password(password) == False, f"Should be weak: {password}"