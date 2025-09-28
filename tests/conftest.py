import pytest
from app import create_app
from database import Database
import os

@pytest.fixture
def app():
    """Create and configure a Flask app for testing."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    # Use test database
    app.config['MYSQL_DATABASE'] = 'test_attendance_system'
    
    yield app

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app."""
    return app.test_cli_runner()

@pytest.fixture
def init_database():
    """Initialize the test database."""
    # Create test database
    connection = Database.get_connection()
    if connection:
        cursor = connection.cursor()
        
        # Read and execute schema
        with open('database/schema.sql', 'r') as f:
            schema_sql = f.read()
        
        # Modify to use test database
        schema_sql = schema_sql.replace('attendance_system', 'test_attendance_system')
        
        # Split by semicolon and execute each statement
        for statement in schema_sql.split(';'):
            if statement.strip():
                cursor.execute(statement)
        
        connection.commit()
        cursor.close()
        connection.close()

@pytest.fixture
def auth_headers(client):
    """Get authentication headers for testing."""
    # Login and get session
    client.post('/login', data={
        'username': 'admin',
        'password': 'admin123'
    })
    return client

class AuthActions:
    def __init__(self, client):
        self._client = client

    def login(self, username='admin', password='admin123'):
        return self._client.post(
            '/login',
            data={'username': username, 'password': password}
        )

    def logout(self):
        return self._client.get('/logout')

@pytest.fixture
def auth(client):
    return AuthActions(client)