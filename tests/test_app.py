"""Tests for the Mergington High School API"""
import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


def test_signup_for_activity_success():
    """Test successfully signing up for an activity"""
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "newstudent@mergington.edu"}
    )
    assert response.status_code == 200
    assert "Signed up" in response.json()["message"]


def test_signup_for_activity_duplicate_prevents_registration():
    """Test that duplicate email registration is rejected"""
    email = "testduplicate@mergington.edu"
    activity = "Programming Class"
    
    # First signup should succeed
    response1 = client.post(
        f"/activities/{activity}/signup",
        params={"email": email}
    )
    assert response1.status_code == 200
    
    # Second signup with same email should fail
    response2 = client.post(
        f"/activities/{activity}/signup",
        params={"email": email}
    )
    assert response2.status_code == 400
    assert "Already registered" in response2.json()["detail"]


def test_signup_normalizes_email_case():
    """Test that email normalization prevents case-sensitive duplicates"""
    activity = "Gym Class"
    
    # First signup with lowercase
    response1 = client.post(
        f"/activities/{activity}/signup",
        params={"email": "casetest@mergington.edu"}
    )
    assert response1.status_code == 200
    
    # Second signup with uppercase should be rejected (normalized to lowercase)
    response2 = client.post(
        f"/activities/{activity}/signup",
        params={"email": "CASETEST@MERGINGTON.EDU"}
    )
    assert response2.status_code == 400
    assert "Already registered" in response2.json()["detail"]


def test_signup_for_nonexistent_activity():
    """Test that signup fails for nonexistent activity"""
    response = client.post(
        "/activities/Nonexistent Club/signup",
        params={"email": "student@mergington.edu"}
    )
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]


def test_get_activities():
    """Test fetching all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert "Gym Class" in data
