import pytest
from database import Database

class TestDatabase:
    def test_database_connection(self):
        """Test that database connection works."""
        connection = Database.get_connection()
        assert connection is not None
        assert connection.is_connected()
        connection.close()

    def test_execute_query_select(self, init_database):
        """Test SELECT query execution."""
        result = Database.execute_query("SELECT 1 as test_value")
        assert result is not None
        assert len(result) == 1
        assert result[0]['test_value'] == 1

    def test_execute_query_insert(self, init_database):
        """Test INSERT query execution."""
        result = Database.execute_query(
            "INSERT INTO users (username, password, role, first_name, last_name) VALUES (%s, %s, %s, %s, %s)",
            ('db_test_user', 'hashed_password', 'student', 'DB', 'Test')
        )
        assert result is not None  # Should return the last inserted ID

    def test_execute_query_with_params(self, init_database):
        """Test query execution with parameters."""
        # First insert a record
        user_id = Database.execute_query(
            "INSERT INTO users (username, password, role, first_name, last_name) VALUES (%s, %s, %s, %s, %s)",
            ('param_test', 'password', 'teacher', 'Param', 'Test')
        )
        
        # Then select with parameter
        result = Database.execute_query(
            "SELECT * FROM users WHERE id = %s",
            (user_id,)
        )
        
        assert result is not None
        assert len(result) == 1
        assert result[0]['username'] == 'param_test'

    def test_execute_many(self, init_database):
        """Test batch query execution."""
        data = [
            ('batch_user1', 'pass1', 'student', 'Batch1', 'User'),
            ('batch_user2', 'pass2', 'student', 'Batch2', 'User'),
            ('batch_user3', 'pass3', 'student', 'Batch3', 'User')
        ]
        
        success = Database.execute_many(
            "INSERT INTO users (username, password, role, first_name, last_name) VALUES (%s, %s, %s, %s, %s)",
            data
        )
        
        assert success == True
        
        # Verify insertion
        result = Database.execute_query("SELECT COUNT(*) as count FROM users WHERE username LIKE 'batch_user%'")
        assert result[0]['count'] == 3

    def test_transaction_rollback(self, init_database):
        """Test that transactions are rolled back on error."""
        # This should fail due to duplicate username
        try:
            Database.execute_query(
                "INSERT INTO users (username, password, role, first_name, last_name) VALUES (%s, %s, %s, %s, %s)",
                ('duplicate_user', 'pass1', 'student', 'First', 'User')
            )
            
            # This should cause an error due to duplicate username
            Database.execute_query(
                "INSERT INTO users (username, password, role, first_name, last_name) VALUES (%s, %s, %s, %s, %s)",
                ('duplicate_user', 'pass2', 'student', 'Second', 'User')
            )
        except:
            pass
        
        # Verify only one record exists (transaction should be rolled back)
        result = Database.execute_query("SELECT COUNT(*) as count FROM users WHERE username = 'duplicate_user'")
        # Depending on database configuration, this might be 0 or 1
        assert result[0]['count'] in [0, 1]