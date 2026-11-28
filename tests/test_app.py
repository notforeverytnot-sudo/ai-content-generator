import pytest
from unittest.mock import patch, MagicMock
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index(client):
    response = client.get('/')
    assert response.status_code == 200

def test_generate_no_topic(client):
    response = client.post('/generate', json={})
    assert response.status_code == 400

@patch('app.get_openai_client')
def test_generate_with_topic(mock_get_client, client):
    # Mocking the OpenAI API response structure for the latest library version
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content="Generated content"))]
    mock_client.chat.completions.create.return_value = mock_response
    
    response = client.post('/generate', json={'topic': 'AI'})
    assert response.status_code == 200
    assert 'content' in response.json.keys()
    assert response.json['content'] == "Generated content"
