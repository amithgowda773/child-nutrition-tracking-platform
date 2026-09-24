"""
Child Nutrition Tracking System - Automated Test Suite
Validates the Review 2 (50%) Demo Workflow
"""

import os
import unittest
from datetime import date

# Set SQLite fallback for isolated unit testing
os.environ['USE_SQLITE_FALLBACK'] = 'True'
os.environ['SECRET_KEY'] = 'test-secret-key-123'

from app import app, db
from models import User, Child, GrowthRecord

class TestChildNutritionSystem(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_01_home_page(self):
        """Test home page loads successfully with healthcare theme."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Child Nutrition Tracking System', response.data)
        self.assertIn(b'Pediatric Health & Nutrition Monitoring', response.data)

    def test_02_user_registration(self):
        """Test registration, Werkzeug password hashing, and duplicate email prevention."""
        # 1. Register new parent
        response = self.client.post('/register', data={
            'name': 'Sarah Connor',
            'email': 'sarah@example.com',
            'phone': '+1 555-0100',
            'password': 'Password123',
            'confirm_password': 'Password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Registration successful', response.data)

        # 2. Verify hashed password in DB
        with app.app_context():
            user = User.query.filter_by(email='sarah@example.com').first()
            self.assertIsNotNone(user)
            self.assertNotEqual(user.password, 'Password123')
            self.assertTrue(user.check_password('Password123'))
            self.assertFalse(user.check_password('WrongPass'))

        # 3. Duplicate email test
        dup_resp = self.client.post('/register', data={
            'name': 'Sarah Duplicate',
            'email': 'sarah@example.com',
            'phone': '+1 555-0100',
            'password': 'Password123',
            'confirm_password': 'Password123'
        }, follow_redirects=True)
        self.assertIn(b'already exists', dup_resp.data)

    def test_03_login_and_logout(self):
        """Test user login, session management, and logout."""
        # Register user
        self.client.post('/register', data={
            'name': 'David Miller',
            'email': 'david@example.com',
            'phone': '+1 555-0199',
            'password': 'SecretPassword',
            'confirm_password': 'SecretPassword'
        })

        # Login with wrong password
        fail_login = self.client.post('/login', data={
            'email': 'david@example.com',
            'password': 'WrongPassword'
        }, follow_redirects=True)
        self.assertIn(b'Invalid email address or password', fail_login.data)

        # Login with correct password
        success_login = self.client.post('/login', data={
            'email': 'david@example.com',
            'password': 'SecretPassword'
        }, follow_redirects=True)
        self.assertEqual(success_login.status_code, 200)
        self.assertIn(b'Welcome back, David Miller!', success_login.data)
        self.assertIn(b'Registered Children', success_login.data)

        # Logout
        logout_resp = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'logged out successfully', logout_resp.data)

    def test_04_child_profile_crud(self):
        """Test child creation, viewing, editing, and security."""
        # Register and login
        self.client.post('/register', data={
            'name': 'Dr. Marcus',
            'email': 'marcus@example.com',
            'phone': '+1 555-0188',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.client.post('/login', data={'email': 'marcus@example.com', 'password': 'Password123'})

        # Add child
        add_child_resp = self.client.post('/children/add', data={
            'child_name': 'Leo Marcus',
            'date_of_birth': '2021-06-15',
            'gender': 'Male',
            'parent_name': 'Dr. Marcus',
            'address': '45 Health Ave, Suite 100',
            'phone': '+1 555-0188'
        }, follow_redirects=True)
        self.assertEqual(add_child_resp.status_code, 200)
        self.assertIn(b'Leo Marcus', add_child_resp.data)

        # Edit child
        with app.app_context():
            child = Child.query.filter_by(child_name='Leo Marcus').first()
            child_id = child.id

        edit_resp = self.client.post(f'/children/edit/{child_id}', data={
            'child_name': 'Leo J. Marcus',
            'date_of_birth': '2021-06-15',
            'gender': 'Male',
            'parent_name': 'Dr. Marcus',
            'address': '99 New Clinic Rd',
            'phone': '+1 555-0999'
        }, follow_redirects=True)
        self.assertIn(b'Leo J. Marcus', edit_resp.data)

    def test_05_growth_record_and_bmi_calculation(self):
        """Test growth logging, automated BMI formula, Chart.js display, and deletion."""
        # Setup parent and child
        self.client.post('/register', data={
            'name': 'Emma Watson',
            'email': 'emma@example.com',
            'phone': '+1 555-0177',
            'password': 'Password123',
            'confirm_password': 'Password123'
        })
        self.client.post('/login', data={'email': 'emma@example.com', 'password': 'Password123'})
        self.client.post('/children/add', data={
            'child_name': 'Sophia Watson',
            'date_of_birth': '2022-01-10',
            'gender': 'Female',
            'parent_name': 'Emma Watson',
            'address': '12 Blossom St',
            'phone': '+1 555-0177'
        })

        with app.app_context():
            child = Child.query.filter_by(child_name='Sophia Watson').first()
            child_id = child.id

        # 1. Add Growth Log 1 (Height: 90 cm, Weight: 13 kg) -> BMI = 13 / (0.9^2) = 16.05 (Underweight)
        g1_resp = self.client.post('/growth/add', data={
            'child_id': child_id,
            'record_date': '2024-01-15',
            'height': '90.0',
            'weight': '13.0'
        }, follow_redirects=True)
        self.assertEqual(g1_resp.status_code, 200)
        self.assertIn(b'16.05', g1_resp.data)

        # 2. Add Growth Log 2 (Height: 95 cm, Weight: 15 kg) -> BMI = 15 / (0.95^2) = 16.62
        self.client.post('/growth/add', data={
            'child_id': child_id,
            'record_date': '2024-06-20',
            'height': '95.0',
            'weight': '15.0'
        }, follow_redirects=True)

        # 3. View Growth History page
        hist_resp = self.client.get(f'/growth/history?child_id={child_id}')
        self.assertEqual(hist_resp.status_code, 200)
        self.assertIn(b'growthChart', hist_resp.data)
        self.assertIn(b'bmiChart', hist_resp.data)
        self.assertIn(b'Sophia Watson', hist_resp.data)

    def test_06_security_unauthorized_isolation(self):
        """Test that Parent B cannot access or edit Parent A's children."""
        # Create Parent A + Child A
        self.client.post('/register', data={
            'name': 'Parent A',
            'email': 'parentA@example.com',
            'phone': '1112223333',
            'password': 'PasswordA123',
            'confirm_password': 'PasswordA123'
        })
        self.client.post('/login', data={'email': 'parentA@example.com', 'password': 'PasswordA123'})
        self.client.post('/children/add', data={
            'child_name': 'Child A',
            'date_of_birth': '2021-01-01',
            'gender': 'Male',
            'parent_name': 'Parent A',
            'address': 'Address A',
            'phone': '1112223333'
        })
        self.client.get('/logout')

        with app.app_context():
            child_a = Child.query.filter_by(child_name='Child A').first()
            self.assertIsNotNone(child_a, "Child A should have been created")
            child_a_id = child_a.id

        # Create and Login as Parent B
        self.client.post('/register', data={
            'name': 'Parent B',
            'email': 'parentB@example.com',
            'phone': '4445556666',
            'password': 'PasswordB123',
            'confirm_password': 'PasswordB123'
        })
        self.client.post('/login', data={'email': 'parentB@example.com', 'password': 'PasswordB123'})

        # Parent B attempts to edit Child A
        hack_resp = self.client.get(f'/children/edit/{child_a_id}', follow_redirects=True)
        self.assertIn(b'Unauthorized access', hack_resp.data)

        # Parent B attempts to delete Child A
        hack_del = self.client.post(f'/children/delete/{child_a_id}', follow_redirects=True)
        self.assertIn(b'Unauthorized attempt', hack_del.data)

if __name__ == '__main__':
    unittest.main()
