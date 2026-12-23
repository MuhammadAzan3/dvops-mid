import pytest
import sys
import os

# App path include kar rahe hain
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../app')))

from app import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    # Every test gets its own temporary storage, never the portal's real data.
    monkeypatch.setitem(app.config, 'DATA_DIR', str(tmp_path))
    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.test_client() as client:
        yield client

# Test Case 1: Complete details & valid submission URL (Must Pass)
def test_valid_submission(client):
    payload = {
        'name': 'Muhammad Azan',
        'reg_num': 'FA21-BSE-049',
        'title': 'DevOps Lab Midterm',
        'submission_url': 'https://github.com/user/devops-lab'
    }
    # A browser form post redirects to the list, so follow it to the saved entry.
    response = client.post('/submit', data=payload, follow_redirects=True)
    assert response.status_code == 201 or response.status_code == 200
    assert b'FA21-BSE-049' in response.data or response.json['status'] == 'success'

# Test Case 2: Missing registration number (Must Fail & Reject)
def test_missing_registration_number(client):
    payload = {
        'name': 'Muhammad Azan',
        'reg_num': '',  # Missing
        'title': 'DevOps Lab Midterm',
        'submission_url': 'https://github.com/user/devops-lab'
    }
    response = client.post('/submit', data=payload)
    assert response.status_code == 400
    assert b'required' in response.data.lower() or 'required' in response.json['message'].lower()

# Test Case 3: Invalid submission URL (Must Fail & Reject)
def test_invalid_submission_url(client):
    payload = {
        'name': 'Muhammad Azan',
        'reg_num': 'FA21-BSE-049',
        'title': 'DevOps Lab Midterm',
        'submission_url': 'not-a-valid-url'  # Invalid URL
    }
    response = client.post('/submit', data=payload)
    assert response.status_code == 400
    assert b'invalid' in response.data.lower() or 'invalid' in response.json['message'].lower()