import os
import re

def find_endpoint_issues():
    templates_dir = 'templates'
    endpoint_pattern = r"url_for\('([^']+)'\)"
    
    print("Searching for endpoint issues in templates...")
    
    for filename in os.listdir(templates_dir):
        if filename.endswith('.html'):
            filepath = os.path.join(templates_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            endpoints = re.findall(endpoint_pattern, content)
            if endpoints:
                print(f"\n📄 {filename}:")
                for endpoint in endpoints:
                    # Check if endpoint follows blueprint naming convention
                    if '.' not in endpoint and endpoint not in ['index']:
                        print(f"   ❌ Potential issue: '{endpoint}'")
                        print(f"      Should probably be: '{suggest_fix(endpoint)}'")
                    else:
                        print(f"   ✅ Correct: '{endpoint}'")

def suggest_fix(endpoint):
    suggestions = {
        'logout': 'auth.logout',
        'login': 'auth.login',
        'student_dashboard': 'student.dashboard',
        'teacher_dashboard': 'teacher.dashboard',
        'admin_dashboard': 'admin.dashboard',
        'dashboard': 'auth.login',
        'add_course': 'admin.add_course',
        'assign_teacher': 'admin.assign_teacher',
        'enroll_student': 'admin.enroll_teacher',
        'teacher_course_view': 'teacher.course_view',
        'update_attendance': 'teacher.update_attendance'
    }
    return suggestions.get(endpoint, f"unknown.{endpoint}")

if __name__ == '__main__':
    find_endpoint_issues()