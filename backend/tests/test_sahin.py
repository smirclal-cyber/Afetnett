from test_backend import client, account

def test_user_management(client):
    c,S=client
    admin=account(c,S,'admin'); member=account(c,S,email='member@example.com'); manager=account(c,S,'yonetici','manager@example.com')
    p='/api/v1/users'
    assert c.get(p,headers=member).status_code==403
    rows=c.get(p,headers=admin).json(); assert len(rows)==3 and all('password_hash' not in r for r in rows)
    target=next(r['id'] for r in rows if r['email']=='member@example.com')
    assert c.patch(f'{p}/{target}/role',headers=manager,json={'role':'admin'}).status_code==403
    assert c.patch(f'{p}/{target}/role',headers=admin,json={'role':'operator'}).json()['role']=='operator'
    assert c.patch(f'{p}/{rows[0]["id"]}/role',headers=admin,json={'role':'operator'}).status_code==400

def test_report_link(client):
    c,S=client; h=account(c,S,'admin'); p='/api/v1'
    d=c.post(p+'/disasters',headers=h,json={'title':'Test','description':'Test','location':'Test'}).json()
    body={'description':'Test','location':'Test','disaster_id':d['id']}
    assert c.post(p+'/reports',headers=h,json={**body,'disaster_id':999}).status_code==404
    assert c.post(p+'/reports',headers=h,json=body).json()['disaster_id']==d['id']
    assert c.delete(p+f'/disasters/{d["id"]}',headers=h).status_code==204
    assert c.get(p+'/reports',headers=h).json()[0]['disaster_id'] is None

def test_frontend(client):
    c,S=client
    assert c.get('/').status_code==200
    assert c.get('/main.js').status_code==200
