# Attendance tracker for academic institutions

A project to track attendance across courses for multiple students with multiple teachers, and admins to validate attendance changes

# How to run

Download or clone the repository

Initialise the database using cmd/terminal:
mysql -u root -p < database/schema.sql
mysql -u root -p < database/sample_data.sql

Initialise the database using powershell:
mysql -u root -p -e 'SOURCE  database/schema.sql'
mysql -u root -p -e 'SOURCE  database/sample_data.sql'

Install all dependencies using the command:
pip install -r requirements.txt

Run the application:
python app.py

Open http://localhost:5000 in your browser to connect

# How to run tests

Setup the test database:
python tests/setup_test_db.py

Run all tests:
python run_tests.py

Run with coverage:
python run_tests.py --coverage

Run only unit tests:
python run_tests.py --type unit

Run only authentication tests:
python run_tests.py --type auth

Run with verbose output:
python run_tests.py --verbose

Using pytest directly:
pytest tests/test_auth.py -v

Skip slow tests:
pytest tests/ -m "not slow"

Coverage for app module:
pytest --cov=app tests/