from test_backend import client, account

def test_map_roles_and_report(client):
    c, S = client
    admin = account(c,S,'admin')
    member = account(c,S,email='member@example.com')
    prefix = '/api/v1'
    geo = prefix+'/locations'
    event = dict(title='Sel',description='Test',location='Bolu')
    d = c.post(prefix+'/disasters',headers=admin,json=event).json()
    position = dict(day='2026-12-18',category='Sel',lat=40.73,lon=31.6)
    link = geo+'/disaster/'+str(d['id'])
    assert c.put(link,headers=member,json=position).status_code==403
    assert c.put(link,headers=admin,json=dict(position,lat=100)).status_code==422
    assert c.put(link,headers=admin,json=position).status_code==200
    assert c.put(link,headers=admin,json=dict(position,lon=32)).status_code==200
    assert c.get(geo,headers=admin).json()[0]['lon']==32
    assert c.get(geo,headers=member).status_code==403
    r=c.post(prefix+'/reports',headers=member,json=dict(description='Test',location='Bolu')).json()
    assert c.put(geo+'/report/'+str(r['id']),headers=admin,json=position).status_code==200
    assert len(c.get(geo,headers=admin).json())==2
    assert c.get(prefix+'/dashboard/kpis',headers=admin).json()['active_reports']==1
    assert c.get(prefix+'/analytics/disasters',headers=admin).json()[0]['title']=='Sel'
    assert c.delete(prefix+'/disasters/'+str(d['id']),headers=admin).status_code==204
    assert len(c.get(geo,headers=admin).json())==1
