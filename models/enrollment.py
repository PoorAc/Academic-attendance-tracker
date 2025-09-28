from database import Database

class Enrollment:
    def __init__(self, id=None, student_id=None, course_id=None, enrolled_at=None):
        self.id = id
        self.student_id = student_id
        self.course_id = course_id
        self.enrolled_at = enrolled_at

    @classmethod
    def enroll_student(cls, student_id, course_id):
        query = "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)"
        return Database.execute_query(query, (student_id, course_id))

    @classmethod
    def remove_student(cls, student_id, course_id):
        query = "DELETE FROM enrollments WHERE student_id = %s AND course_id = %s"
        return Database.execute_query(query, (student_id, course_id))

    @classmethod
    def get_students_in_course(cls, course_id):
        query = """SELECT u.id, u.username, u.first_name, u.last_name, u.email 
                  FROM users u JOIN enrollments e ON u.id = e.student_id 
                  WHERE e.course_id = %s AND u.role = 'student' 
                  ORDER BY u.first_name, u.last_name"""
        return Database.execute_query(query, (course_id,))