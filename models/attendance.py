from database import Database
from datetime import date

class Attendance:
    def __init__(self, id=None, student_id=None, course_id=None, 
                 attendance_date=None, status=None, marked_by=None, marked_at=None):
        self.id = id
        self.student_id = student_id
        self.course_id = course_id
        self.attendance_date = attendance_date
        self.status = status
        self.marked_by = marked_by
        self.marked_at = marked_at

    @classmethod
    def mark_attendance(cls, student_id, course_id, attendance_date, status, marked_by):
        # Check if attendance already exists
        query = """SELECT id FROM attendance 
                  WHERE student_id=%s AND course_id=%s AND attendance_date=%s"""
        existing = Database.execute_query(query, (student_id, course_id, attendance_date))
        
        if existing:
            # Update existing attendance
            query = """UPDATE attendance SET status=%s, marked_by=%s 
                      WHERE student_id=%s AND course_id=%s AND attendance_date=%s"""
            return Database.execute_query(query, (status, marked_by, student_id, course_id, attendance_date))
        else:
            # Insert new attendance
            query = """INSERT INTO attendance (student_id, course_id, attendance_date, status, marked_by) 
                      VALUES (%s, %s, %s, %s, %s)"""
            return Database.execute_query(query, (student_id, course_id, attendance_date, status, marked_by))

    @classmethod
    def get_student_attendance(cls, student_id, course_id):
        query = """SELECT * FROM attendance 
                  WHERE student_id=%s AND course_id=%s 
                  ORDER BY attendance_date DESC"""
        results = Database.execute_query(query, (student_id, course_id))
        return [cls(**result) for result in results] if results else []

    @classmethod
    def get_course_attendance_for_date(cls, course_id, attendance_date):
        query = """SELECT student_id, status FROM attendance 
                  WHERE course_id=%s AND attendance_date=%s"""
        results = Database.execute_query(query, (course_id, attendance_date))
        return {result['student_id']: result['status'] for result in results} if results else {}

    @classmethod
    def get_attendance_stats(cls, student_id, course_id):
        query = """SELECT status, COUNT(*) as count FROM attendance 
                  WHERE student_id=%s AND course_id=%s GROUP BY status"""
        results = Database.execute_query(query, (student_id, course_id))
        return {result['status']: result['count'] for result in results} if results else {}