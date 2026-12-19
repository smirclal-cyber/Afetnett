from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}

def test_swagger():
    assert client.get('/docs').status_code == 200

def test_openapi():
    assert '/api/v1/health' in client.get('/openapi.json').json()['paths']
