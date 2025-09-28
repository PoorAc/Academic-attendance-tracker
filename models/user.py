from database import Database
import bcrypt

class User:
    def __init__(self, id=None, username=None, password=None, role=None, 
                 first_name=None, last_name=None, email=None, created_at=None):
        self.id = id
        self.username = username
        self.password = password
        self.role = role
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.created_at = created_at

    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    @staticmethod
    def check_password(password, hashed):
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    @classmethod
    def get_by_username(cls, username):
        query = "SELECT * FROM users WHERE username = %s"
        result = Database.execute_query(query, (username,))
        if result:
            return cls(**result[0])
        return None

    @classmethod
    def get_by_id(cls, user_id):
        query = "SELECT * FROM users WHERE id = %s"
        result = Database.execute_query(query, (user_id,))
        if result:
            return cls(**result[0])
        return None

    @classmethod
    def get_all_by_role(cls, role):
        query = "SELECT * FROM users WHERE role = %s ORDER BY first_name, last_name"
        results = Database.execute_query(query, (role,))
        return [cls(**result) for result in results] if results else []

    def save(self):
        if self.id:
            # Update existing user
            query = """UPDATE users SET username=%s, first_name=%s, last_name=%s, 
                      email=%s, role=%s WHERE id=%s"""
            Database.execute_query(query, (self.username, self.first_name, 
                                         self.last_name, self.email, self.role, self.id))
        else:
            # Insert new user
            query = """INSERT INTO users (username, password, role, first_name, last_name, email) 
                      VALUES (%s, %s, %s, %s, %s, %s)"""
            self.id = Database.execute_query(query, (self.username, self.password, 
                                                   self.role, self.first_name, 
                                                   self.last_name, self.email))
        return self.id