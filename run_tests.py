#!/usr/bin/env python3
"""
Enhanced test runner for Attendance Tracking System
"""

import pytest
import sys
import os
import argparse

def run_tests(test_type="all", coverage=False, verbose=False):
    """Run tests with different configurations."""
    # Add the project root to Python path
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)
    
    pytest_args = []
    
    if verbose:
        pytest_args.append('-v')
    
    if coverage:
        pytest_args.extend(['--cov', '.', '--cov-report', 'html', '--cov-report', 'term'])
    
    # Test type selection
    if test_type == "unit":
        pytest_args.extend(['-m', 'unit', 'tests/'])
    elif test_type == "integration":
        pytest_args.extend(['-m', 'integration', 'tests/'])
    elif test_type == "auth":
        pytest_args.append('tests/test_auth.py')
    elif test_type == "models":
        pytest_args.append('tests/test_models.py')
    elif test_type == "student":
        pytest_args.append('tests/test_student.py')
    elif test_type == "teacher":
        pytest_args.append('tests/test_teacher.py')
    elif test_type == "admin":
        pytest_args.append('tests/test_admin.py')
    else:  # all
        pytest_args.append('tests/')
    
    print(f"Running tests with args: {pytest_args}")
    exit_code = pytest.main(pytest_args)
    return exit_code

def main():
    """Main function to handle command line arguments."""
    parser = argparse.ArgumentParser(description='Run tests for Attendance Tracking System')
    parser.add_argument('--type', choices=['all', 'unit', 'integration', 'auth', 'models', 'student', 'teacher', 'admin'],
                       default='all', help='Type of tests to run')
    parser.add_argument('--coverage', action='store_true', help='Generate coverage report')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    exit_code = run_tests(
        test_type=args.type,
        coverage=args.coverage,
        verbose=args.verbose
    )
    
    sys.exit(exit_code)

if __name__ == '__main__':
    main()