from database import Database
import os

def setup_test_database():
    """Create and initialize test database."""
    print("Setting up test database...")
    
    # Read schema
    with open('database/schema.sql', 'r') as f:
        schema_sql = f.read()
    
    # Modify to use test database
    schema_sql = schema_sql.replace('attendance_system', 'test_attendance_system')
    
    # Execute schema
    connection = Database.get_connection()
    if connection:
        cursor = connection.cursor()
        
        try:
            # Split by semicolon and execute each statement
            for statement in schema_sql.split(';'):
                if statement.strip():
                    cursor.execute(statement)
            
            connection.commit()
            print("Test database created successfully!")
            
        except Exception as e:
            print(f"Error creating test database: {e}")
            connection.rollback()
        finally:
            cursor.close()
            connection.close()

if __name__ == '__main__':
    setup_test_database()