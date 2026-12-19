import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db import Base,User,get_db
from app.security import verify_password
@pytest.fixture
def client(tmp_path):
    e=create_engine(f'sqlite:///{tmp_path}/test.db',connect_args={'check_same_thread':False}); Base.metadata.create_all(e); S=sessionmaker(bind=e)
    def dep():
        with S() as s: yield s
    app.dependency_overrides[get_db]=dep
    yield TestClient(app),S
    app.dependency_overrides.clear(); e.dispose()
def account(c,S,role='ekip_uyesi',email='test@example.com'):
    data={'email':email,'name':'Test','password':'StrongPassword123'}
    assert c.post('/api/v1/auth/register',json=data).status_code==201
    with S() as s:
        u=s.scalar(select(User).where(User.email==email)); assert u.password_hash!=data['password']; assert verify_password(data['password'],u.password_hash); u.role=role;s.commit()
    r=c.post('/api/v1/auth/login',json={'email':email,'password':data['password']}); assert r.status_code==200
    return {'Authorization':'Bearer '+r.json()['access_token']}
def test_auth(client):
    c,S=client; h=account(c,S)
    assert c.get('/api/v1/auth/me',headers=h).json()['role']=='ekip_uyesi'
    assert c.get('/api/v1/auth/me').status_code==401
    assert c.get('/api/v1/auth/me',headers={'Authorization':'Bearer invalid'}).status_code==401
    assert c.post('/api/v1/auth/login',json={'email':'test@example.com','password':'wrong'}).status_code==401
    assert c.post('/api/v1/auth/register',json={'email':'test@example.com','name':'Test','password':'StrongPassword123'}).status_code==409
    assert c.post('/api/v1/auth/register',json={'email':'bad','name':'Test','password':'short'}).status_code==422
def test_disasters(client):
    c,S=client; h=account(c,S,'admin'); member=account(c,S,email='member@example.com'); p='/api/v1/disasters'; data={'title':'Sel','description':'Test','location':'Ankara'}
    assert c.get(p,headers=h).json()==[]
    assert c.post(p,json=data,headers=member).status_code==403
    r=c.post(p,json=data,headers=h); assert r.status_code==201; i=r.json()['id']
    assert len(c.get(p,headers=member).json())==1
    assert c.put(f'{p}/{i}',json={**data,'title':'Yeni'},headers=h).json()['title']=='Yeni'
    assert c.delete(f'{p}/{i}',headers=member).status_code==403
    assert c.delete(f'{p}/{i}',headers=h).status_code==204
    assert c.delete(f'{p}/{i}',headers=h).status_code==404
@pytest.mark.parametrize('role',['admin','yonetici','operator','ekip_uyesi'])
def test_reports(client,role):
    c,S=client; h=account(c,S,role); p='/api/v1/reports'; r=c.post(p,json={'description':'Test','location':'Ankara'},headers=h); assert r.status_code==201; i=r.json()['id']
    assert len(c.get(p,headers=h).json())==1
    assert c.patch(f'{p}/{i}/status',json={'status':'onaylandi'},headers=h).status_code==(403 if role=='ekip_uyesi' else 200)
    if role!='ekip_uyesi':
        assert c.patch(f'{p}/{i}/status',json={'status':'bad'},headers=h).status_code==422
        assert c.patch(f'{p}/999/status',json={'status':'onaylandi'},headers=h).status_code==404
