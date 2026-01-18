import pytest
import requests
from unittest.mock import patch, Mock


# -------------------------------------------------
# Fixtures
# -------------------------------------------------
@pytest.fixture
def base_url():
    return "https://api.example.com"


# -------------------------------------------------
# Tests
# -------------------------------------------------
def test_get_user_success(base_url):
    with patch("requests.get") as mock_get:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": 1, "name": "John Doe"}
        mock_get.return_value = mock_response

        response = requests.get(f"{base_url}/users/1")

        mock_get.assert_called_once_with(f"{base_url}/users/1")
        assert response.status_code == 200
        assert response.json() == {"id": 1, "name": "John Doe"}


def test_get_user_not_found(base_url):
    with patch("requests.get") as mock_get:
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"error": "User not found"}
        mock_get.return_value = mock_response

        response = requests.get(f"{base_url}/users/999")

        mock_get.assert_called_once_with(f"{base_url}/users/999")
        assert response.status_code == 404
        assert response.json()["error"] == "User not found"


def test_create_user_success(base_url):
    with patch("requests.post") as mock_post:
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "id": 2,
            "name": "Jane Smith",
            "email": "jane@example.com",
        }
        mock_post.return_value = mock_response

        payload = {"name": "Jane Smith", "email": "jane@example.com"}
        response = requests.post(f"{base_url}/users", json=payload)

        mock_post.assert_called_once_with(
            f"{base_url}/users",
            json=payload,
        )
        assert response.status_code == 201
        assert response.json()["id"] == 2


def test_update_user_success(base_url):
    with patch("requests.put") as mock_put:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 1,
            "name": "John Updated",
            "email": "john.updated@example.com",
        }
        mock_put.return_value = mock_response

        payload = {
            "name": "John Updated",
            "email": "john.updated@example.com",
        }
        response = requests.put(f"{base_url}/users/1", json=payload)

        mock_put.assert_called_once_with(
            f"{base_url}/users/1",
            json=payload,
        )
        assert response.status_code == 200
        assert response.json()["name"] == "John Updated"


def test_delete_user_success(base_url):
    with patch("requests.delete") as mock_delete:
        mock_response = Mock()
        mock_response.status_code = 204
        mock_delete.return_value = mock_response

        response = requests.delete(f"{base_url}/users/1")

        mock_delete.assert_called_once_with(f"{base_url}/users/1")
        assert response.status_code == 204
