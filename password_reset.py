from database import Database
import bcrypt

def reset_passwords():
    # Known passwords and their bcrypt hashes
    users_passwords = [
        ('admin', 'admin123'),
        ('teacher1', 'teacher123'),
        ('teacher2', 'teacher123'),
        ('student1', 'student123'),
        ('student2', 'student123'),
        ('student3', 'student123')
    ]
    
    for username, password in users_passwords:
        # Hash the password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Find original password
        query1 = f"SELECT password FROM users WHERE username = '{username}'"
        original = Database.execute_query(query1)
        
        # Update the database
        query2 = "UPDATE users SET password = %s WHERE username = %s"
        Database.execute_query(query2, (hashed_password, username))
        
        # Find changed password
        changed = Database.execute_query(query1)
        
        # Output if password has been updated
        if original != changed:
            print(f"✓ Password reset for {username}")
        else:
            print(f"✗ Failed to reset password for {username}")

if __name__ == '__main__':
    reset_passwords()
    print("Password reset complete!")