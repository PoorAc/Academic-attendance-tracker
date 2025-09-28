USE attendance_system;

-- Insert default admin user (password: admin123)
INSERT INTO users (username, password, role, first_name, last_name, email) 
VALUES ('admin', '$2b$12$K5T5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'admin', 'System', 'Administrator', 'admin@school.edu');

-- Insert sample teachers (password: teacher123)
INSERT INTO users (username, password, role, first_name, last_name, email) 
VALUES 
('teacher1', '$2b$12$T5O5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'teacher', 'John', 'Smith', 'john.smith@school.edu'),
('teacher2', '$2b$12$T5O5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'teacher', 'Sarah', 'Johnson', 'sarah.johnson@school.edu');

-- Insert sample students (password: student123)
INSERT INTO users (username, password, role, first_name, last_name, email) 
VALUES 
('student1', '$2b$12$S5O5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'student', 'Alice', 'Brown', 'alice.brown@school.edu'),
('student2', '$2b$12$S5O5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'student', 'Bob', 'Wilson', 'bob.wilson@school.edu'),
('student3', '$2b$12$S5O5O5O5O5O5O5O5O5O5Oe5O5O5O5O5O5O5O5O5O5O5O5O5O5O', 'student', 'Carol', 'Davis', 'carol.davis@school.edu');

-- Insert sample courses
INSERT INTO courses (course_code, course_name, description, created_by) 
VALUES 
('MATH101', 'Calculus I', 'Introduction to differential and integral calculus', 1),
('PHYS101', 'Physics I', 'Fundamental principles of mechanics and thermodynamics', 1),
('CS101', 'Introduction to Programming', 'Basic programming concepts using Python', 1);

-- Assign teachers to courses
INSERT INTO teacher_assignments (teacher_id, course_id) 
VALUES 
(2, 1), -- teacher1 to MATH101
(3, 2), -- teacher2 to PHYS101
(2, 3); -- teacher1 to CS101

-- Enroll students in courses
INSERT INTO enrollments (student_id, course_id) 
VALUES 
(4, 1), -- student1 in MATH101
(4, 2), -- student1 in PHYS101
(5, 1), -- student2 in MATH101
(5, 3), -- student2 in CS101
(6, 2), -- student3 in PHYS101
(6, 3); -- student3 in CS101