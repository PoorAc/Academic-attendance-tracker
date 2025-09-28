from database import Database

class Course:
    def __init__(self, id=None, course_code=None, course_name=None, 
                 description=None, created_by=None, created_at=None):
        self.id = id
        self.course_code = course_code
        self.course_name = course_name
        self.description = description
        self.created_by = created_by
        self.created_at = created_at

    @classmethod
    def get_all(cls):
        query = "SELECT * FROM courses ORDER BY course_code"
        results = Database.execute_query(query)
        return [cls(**result) for result in results] if results else []

    @classmethod
    def get_by_id(cls, course_id):
        query = "SELECT * FROM courses WHERE id = %s"
        result = Database.execute_query(query, (course_id,))
        if result:
            return cls(**result[0])
        return None

    @classmethod
    def get_by_teacher(cls, teacher_id):
        query = """SELECT c.* FROM courses c 
                  JOIN teacher_assignments ta ON c.id = ta.course_id 
                  WHERE ta.teacher_id = %s ORDER BY c.course_code"""
        results = Database.execute_query(query, (teacher_id,))
        return [cls(**result) for result in results] if results else []

    @classmethod
    def get_by_student(cls, student_id):
        query = """SELECT c.* FROM courses c 
                  JOIN enrollments e ON c.id = e.course_id 
                  WHERE e.student_id = %s ORDER BY c.course_code"""
        results = Database.execute_query(query, (student_id,))
        return [cls(**result) for result in results] if results else []

    def save(self):
        if self.id:
            # Update existing course
            query = """UPDATE courses SET course_code=%s, course_name=%s, 
                      description=%s WHERE id=%s"""
            Database.execute_query(query, (self.course_code, self.course_name, 
                                         self.description, self.id))
        else:
            # Insert new course
            query = """INSERT INTO courses (course_code, course_name, description, created_by) 
                      VALUES (%s, %s, %s, %s)"""
            self.id = Database.execute_query(query, (self.course_code, self.course_name, 
                                                   self.description, self.created_by))
        return self.id

    def delete(self):
        if self.id:
            query = "DELETE FROM courses WHERE id = %s"
            Database.execute_query(query, (self.id,))
            return True
        return False