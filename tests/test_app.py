"""
Tests for the Mergington High School API
Uses AAA (Arrange-Act-Assert) testing pattern
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """Fixture providing a test client for the FastAPI app"""
    return TestClient(app)


class TestActivitiesEndpoint:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client):
        """Test retrieving all activities"""
        # Arrange
        expected_activities = ["Chess Club", "Programming Class", "Gym Class"]
        
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        assert response.status_code == 200
        assert isinstance(data, dict)
        for activity in expected_activities:
            assert activity in data
    
    def test_activities_contain_required_fields(self, client):
        """Test that all activities have required structure"""
        # Arrange
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        # Act
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        assert response.status_code == 200
        for activity_name, activity_data in activities.items():
            for field in required_fields:
                assert field in activity_data, f"Missing field '{field}' in {activity_name}"
            assert isinstance(activity_data["participants"], list)


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_new_participant_success(self, client):
        """Test successfully signing up a new participant"""
        # Arrange
        activity_name = "Chess Club"
        new_email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={new_email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        
        # Verify participant was added
        activities = client.get("/activities").json()
        assert new_email in activities[activity_name]["participants"]
    
    def test_signup_duplicate_email_rejected(self, client):
        """Test that duplicate signup attempts are rejected"""
        # Arrange
        activity_name = "Chess Club"
        duplicate_email = "duplicate_student@mergington.edu"
        
        # Act - First signup
        client.post(
            f"/activities/{activity_name}/signup?email={duplicate_email}"
        )
        
        # Act - Attempt duplicate signup
        response = client.post(
            f"/activities/{activity_name}/signup?email={duplicate_email}"
        )
        
        # Assert
        assert response.status_code == 400
        error_detail = response.json()["detail"]
        assert "already signed up" in error_detail
    
    def test_signup_nonexistent_activity_returns_404(self, client):
        """Test signup attempt for non-existent activity"""
        # Arrange
        fake_activity = "Nonexistent Activity"
        test_email = "test@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{fake_activity}/signup?email={test_email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]


class TestUnregisterEndpoint:
    """Tests for POST /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_existing_participant_success(self, client):
        """Test successfully unregistering an existing participant"""
        # Arrange
        activity_name = "Programming Class"
        test_email = "unregister_test@mergington.edu"
        
        # First, sign up the participant
        client.post(
            f"/activities/{activity_name}/signup?email={test_email}"
        )
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/unregister?email={test_email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]
        
        # Verify participant was removed
        activities = client.get("/activities").json()
        assert test_email not in activities[activity_name]["participants"]
    
    def test_unregister_non_registered_participant_returns_400(self, client):
        """Test unregistering a participant who is not registered"""
        # Arrange
        activity_name = "Gym Class"
        unregistered_email = "notregistered@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/unregister?email={unregistered_email}"
        )
        
        # Assert
        assert response.status_code == 400
        error_detail = response.json()["detail"]
        assert "not registered" in error_detail
    
    def test_unregister_from_nonexistent_activity_returns_404(self, client):
        """Test unregistering from a non-existent activity"""
        # Arrange
        fake_activity = "Nonexistent Activity"
        test_email = "test@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{fake_activity}/unregister?email={test_email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]


class TestRootEndpoint:
    """Tests for GET / endpoint"""
    
    def test_root_redirects_to_index(self, client):
        """Test that root path redirects to static/index.html"""
        # Arrange
        expected_redirect_url = "/static/index.html"
        
        # Act
        response = client.get("/", follow_redirects=False)
        
        # Assert
        assert response.status_code == 307
        assert response.headers["location"] == expected_redirect_url
