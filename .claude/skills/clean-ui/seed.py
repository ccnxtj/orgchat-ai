import sys, datetime as dt, traceback
sys.path.insert(0, '.')
import database as d
d.init_db()
U=[("somchai","สมชาย ใจดี","admin"),("nok","นก พงษ์ไพร","user"),("ploy","พลอย ศรีสุข","user"),("bank","แบงค์ วัฒนา","user"),("mint","มิ้นท์ อารีย์","user")]
for u,n,r in U: d.admin_create_user(u,"Passw0rd!123",role=r,email=u+"@example.com",display_name=n)
oid,_=d.create_organization("บริษัท ตัวอย่าง จำกัด","somchai")
for u,n,r in U[1:]: d.add_org_member(oid,u,"member","somchai")
from db.connection import _get_conn
def sql(q,*a):
    c=_get_conn(); c.cursor().execute(q,a); c.commit(); c.close()
def t(f):
    try: return f()
    except Exception as e: print('seed skip:', repr(e)[:150])
t(lambda: sql("UPDATE organizations SET plan='business' WHERE id=?",oid))
r=t(lambda: d.create_room("ทีมการตลาด","somchai",[u[0] for u in U],org_id=oid)); rid=r[0] if isinstance(r,tuple) else r
r2=t(lambda: d.create_room("ฝ่ายบัญชี","somchai",["somchai","nok"],org_id=oid))
for u,m in [("nok","สวัสดีค่ะ ทุกคน"),("somchai","สวัสดีครับ วันนี้ประชุมบ่ายสองนะครับ"),("ploy","รับทราบค่ะ เตรียมสไลด์ไว้แล้ว"),("bank","ผมขอเลื่อนเป็นบ่ายสามได้ไหมครับ ติดลูกค้าช่วงเที่ยงถึงบ่ายสอง น่าจะกลับมาไม่ทัน"),("somchai","ได้ครับ บ่ายสามเจอกัน")]:
    t(lambda: d.add_room_message(rid,u,m))
t(lambda: d.create_org_announcement(oid,"วันหยุดปีใหม่","บริษัทหยุด 31 ธ.ค. ถึง 2 ม.ค.","normal","somchai"))
for c,a in [("ยินดีต้อนรับพนักงานใหม่ คุณมิ้นท์ ฝ่ายขายครับ","somchai"),("ฝากกรอกแบบสำรวจสวัสดิการภายในวันศุกร์นี้นะคะ","nok")]: t(lambda: d.add_post(c,a,org_id=oid))
for n,c in [("คุณวิภา","ร้านกาแฟดอยสูง"),("คุณธนา","ธนาเทรดดิ้ง"),("คุณอร","อรพรรณดีไซน์")]: t(lambda: d.crm_customer_create(oid,dict(name=n,company=c,phone="02-000-0000",email="c@example.com")))
for n,s,tot in [("คุณวิภา","draft",10700),("คุณธนา","sent",53500),("คุณอร","accepted",24610)]:
    t(lambda: d.quotation_create(oid,dict(customer_name=n,items=[dict(name="ค่าบริการ",qty=1,price=tot)],subtotal=tot,total=tot,status=s,created_by="somchai")))
today=dt.date.today()
for u,s,e,k in [("nok",5,6,"vacation"),("bank",1,1,"sick")]: t(lambda: d.create_leave_request(u,k,str(today+dt.timedelta(s)),str(today+dt.timedelta(e)),"ธุระครอบครัว",org_id=oid))
for u,h,st in [("nok","08:52:00","on_time"),("ploy","09:21:00","late")]: t(lambda: d.record_attendance(u,oid,"check_in",status=st,custom_time=h))
for n,(ti,c,h) in enumerate([("ประชุมทีมขาย","Meeting","10:00"),("ส่งรายงานภาษี","Task","09:00"),("เลี้ยงต้อนรับพนักงานใหม่","Event","18:00"),("นัดลูกค้า ร้านกาแฟดอยสูง","Meeting","14:00"),("สั่งของเข้าออฟฟิศ","Task","11:00"),("อบรมความปลอดภัย","Event","13:00")]):
    t(lambda: d.add_schedule("somchai",ti,str(today+dt.timedelta([0,0,3,0,0,7][n])),category=c,start_time=h,is_public=n%2,org_id=oid))
t(lambda: d.add_category("นโยบายบริษัท",created_by="somchai",org_id=oid))
import notification_db as n
t(lambda: n.add_notification("somchai","info","คำขอลาใหม่","นก พงษ์ไพร ขอลาพักร้อน 2 วัน"))
print("org",oid,"room",rid)
