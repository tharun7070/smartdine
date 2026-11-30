import os, tempfile, unittest
from datetime import datetime,timedelta
from pathlib import Path
TMP=tempfile.TemporaryDirectory(); os.environ['DINE_DB']=str(Path(TMP.name)/'test.db'); os.environ['STAFF_PIN']='test-secret'; os.environ['GROQ_KEY']=''; os.environ['GROQ_API_KEY']=''; os.environ['ENABLE_SMS']='0'; os.environ['PUBLIC_URL']='http://localhost:8000'; os.environ['TAX_PERCENT']='5'
from app import app,TZ
from fastapi.testclient import TestClient
c=TestClient(app); staff={'X-Staff-Pin':'test-secret'}
class TestFlow(unittest.TestCase):
    def test_01_menu_and_access(self):
        self.assertEqual(c.get('/').status_code,200); self.assertEqual(len(c.get('/api/menu').json()),22); self.assertEqual(c.get('/api/staff/dashboard').status_code,401); self.assertEqual(c.get('/api/staff/dashboard',headers=staff).status_code,200)
    def test_02_complete_dining(self):
        s=c.post('/api/staff/sessions',headers=staff,json={'table_id':1,'party':2}); self.assertEqual(s.status_code,200,s.text); sid=s.json()['id']; path='/api/sessions/'+sid
        self.assertEqual(c.post('/api/staff/sessions',headers=staff,json={'table_id':1,'party':1}).status_code,409)
        self.assertEqual(c.get('/api/staff/sessions/'+sid+'/qr',headers=staff).headers['content-type'],'image/png')
        m=c.get('/api/menu').json()[0]; mid=m['id']; r=c.post(path+'/chat',json={'message':'What is Masala Dosa?'}).json(); self.assertIn('₹120',r['reply']); self.assertEqual(r['items'],[])
        r=c.post(path+'/chat',json={'message':'Add two Masala Dosas'}).json(); self.assertEqual(r['items'][0]['qty'],2); self.assertEqual(c.get(path).json()['orders'],[])
        self.assertIn('verify',c.post(path+'/chat',json={'message':'Is Masala Dosa safe for a peanut allergy?'}).json()['reply'])
        c.patch('/api/staff/menu/'+str(mid),headers=staff,json={'available':False}); payload={'request_id':'order-test-1','items':[{'menu_id':mid,'qty':2,'note':'less spicy'}]}; self.assertEqual(c.post(path+'/orders',json=payload).status_code,409)
        c.patch('/api/staff/menu/'+str(mid),headers=staff,json={'available':True}); r=c.post(path+'/orders',json=payload); self.assertEqual(r.status_code,200,r.text); oid=r.json()['id']; self.assertEqual(c.post(path+'/orders',json=payload).json()['id'],oid)
        self.assertEqual(c.post(path+'/bill').status_code,409); self.assertEqual(c.patch('/api/staff/orders/'+str(oid),headers=staff,json={'status':'Served'}).status_code,409)
        self.assertEqual(c.post(path+'/requests',json={'message':'Water please'}).status_code,200)
        for st in ['Accepted','Preparing','Ready','Served']: self.assertEqual(c.patch('/api/staff/orders/'+str(oid),headers=staff,json={'status':st}).status_code,200)
        # Existing line retains original price after menu update.
        c.patch('/api/staff/menu/'+str(mid),headers=staff,json={'price':999}); b=c.post(path+'/bill').json(); self.assertEqual((b['subtotal'],b['tax'],b['total']),(24000,1200,25200)); self.assertEqual(c.post(path+'/bill').json()['id'],b['id']); self.assertTrue(c.get(path+'/bill.pdf').content.startswith(b'%PDF'))
        self.assertEqual(c.post(path+'/orders',json={**payload,'request_id':'another-order'}).status_code,409); self.assertEqual(c.post(path+'/send-bill',json={'phone':'+919876543210'}).status_code,503)
        self.assertEqual(c.post('/api/staff/sessions/'+sid+'/settle',headers=staff,json={'method':'UPI'}).status_code,200); self.assertEqual(c.get(path).json()['session']['status'],'Closed')
        self.assertEqual(c.post('/api/staff/sessions',headers=staff,json={'table_id':1,'party':1}).status_code,200)
    def test_03_reservation_capacity_and_checkin(self):
        start=(datetime.now(TZ)+timedelta(minutes=5)).replace(microsecond=0).isoformat(); payload={'name':'Demo guest','party':6,'start':start}
        rs=[c.post('/api/reservations',json=payload) for _ in range(5)]; self.assertTrue(all(r.status_code==200 for r in rs[:4])); self.assertEqual(rs[4].status_code,409)
        r=rs[0].json(); self.assertEqual(c.post('/api/staff/sessions',headers=staff,json={'table_id':r['table_id'],'party':2}).status_code,409)
        q=c.post('/api/staff/sessions',headers=staff,json={'table_id':r['table_id'],'party':6,'reservation_id':r['id']}); self.assertEqual(q.status_code,200,q.text)
        self.assertEqual(c.post('/api/staff/reservations/'+rs[1].json()['id']+'/cancel',headers=staff).status_code,200)
        self.assertEqual(c.post('/api/reservations',json=payload).status_code,200)
