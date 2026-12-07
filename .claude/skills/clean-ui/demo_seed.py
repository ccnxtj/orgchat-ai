# Demo data that looks like a real small company after a few weeks of use.
# Run by demo.sh inside its own copy of the app, never against the real database.
# Times are written in UTC (the database stores UTC without a zone), from Bangkok local times.
import sys, json, random, datetime as dt
from pathlib import Path
sys.path.insert(0, '.')
import database as d
from db.connection import _get_conn

random.seed(7)
d.init_db()
NOW = dt.datetime.now()
TODAY = NOW.date()
PW = "Passw0rd!123"


def t(f):
    try:
        return f()
    except Exception as e:
        print('skip:', repr(e)[:160])


def sql(q, *a):
    c = _get_conn(); cur = c.cursor(); cur.execute(q, a); c.commit(); r = cur.lastrowid; c.close(); return r


def utc(days_ago=0, hh=9, mm=0):
    """Bangkok local day/time -> UTC text for the database."""
    local = dt.datetime.combine(TODAY - dt.timedelta(days=days_ago), dt.time(hh, mm))
    return (local - dt.timedelta(hours=7)).strftime('%Y-%m-%d %H:%M:%S')


def day(n):
    return str(TODAY + dt.timedelta(days=n))


def workdays_back(n):
    out, k = [], 0
    while len(out) < n:
        k += 1
        x = TODAY - dt.timedelta(days=k)
        if x.weekday() < 5:
            out.append(x)
    return out


# ── คนและฝ่าย ─────────────────────────────────────────────
PEOPLE = [
    # username, ชื่อ, role, ฝ่าย, ตำแหน่ง
    ("somchai", "สมชาย ใจดี", "admin", "บริหาร", "กรรมการผู้จัดการ"),
    ("kanya", "กัญญา รุ่งเรือง", "admin", "บริหาร", "ผู้จัดการฝ่ายบุคคล"),
    ("nok", "นก พงษ์ไพร", "user", "บัญชีและการเงิน", "หัวหน้าฝ่ายบัญชี"),
    ("pim", "พิมพ์ชนก แสงทอง", "user", "บัญชีและการเงิน", "เจ้าหน้าที่บัญชี"),
    ("bank", "แบงค์ วัฒนา", "user", "ฝ่ายขาย", "ผู้จัดการฝ่ายขาย"),
    ("mint", "มิ้นท์ อารีย์", "user", "ฝ่ายขาย", "พนักงานขาย"),
    ("top", "ท็อป ศักดิ์ดี", "user", "ฝ่ายขาย", "พนักงานขาย"),
    ("ploy", "พลอย ศรีสุข", "user", "การตลาด", "หัวหน้าการตลาด"),
    ("fern", "เฟิร์น ชลธาร", "user", "การตลาด", "กราฟิกดีไซเนอร์"),
    ("art", "อาร์ต ปัญญาดี", "user", "การตลาด", "คอนเทนต์ครีเอเตอร์"),
    ("beam", "บีม ธนากร", "user", "ไอที", "ผู้ดูแลระบบ"),
    ("oat", "โอ๊ต กิตติพงษ์", "user", "ไอที", "นักพัฒนาเว็บ"),
    ("joy", "จอย มณีรัตน์", "user", "ปฏิบัติการ", "หัวหน้าคลังสินค้า"),
    ("boy", "บอย สมบัติ", "user", "ปฏิบัติการ", "พนักงานจัดส่ง"),
    ("nam", "น้ำ ทิพวรรณ", "user", "ปฏิบัติการ", "ธุรการ"),
    ("ice", "ไอซ์ วรวุฒิ", "user", "ฝ่ายขาย", "พนักงานขาย (ทดลองงาน)"),
]
U = [p[0] for p in PEOPLE]
NAME = {p[0]: p[1] for p in PEOPLE}
for u, n, r, dep, pos in PEOPLE:
    t(lambda: d.admin_create_user(u, PW, role=r, email=f"{u}@baitong.example", display_name=n, department=dep,
                                  can_view_kb=True, can_edit_kb=r == "admin"))
    t(lambda: d.admin_update_user(u, position=pos, department=dep))

oid, _ = d.create_organization("บริษัท ใบตอง ครีเอทีฟ จำกัด", "somchai")
for u, n, r, dep, pos in PEOPLE[1:]:
    t(lambda: d.add_org_member(oid, u, "admin" if r == "admin" else "member", "somchai"))
t(lambda: sql("UPDATE organizations SET plan='business' WHERE id=?", oid))
for name, color, icon, head in [("บริหาร", "#2563eb", "briefcase", "somchai"), ("บัญชีและการเงิน", "#d97706", "wallet", "nok"),
                                ("ฝ่ายขาย", "#059669", "handshake", "bank"), ("การตลาด", "#7c3aed", "megaphone", "ploy"),
                                ("ไอที", "#475569", "monitor", "beam"), ("ปฏิบัติการ", "#0891b2", "truck", "joy")]:
    t(lambda: d.create_org_department(oid, name, "", color, icon, head))
for u, m in [("nok", "somchai"), ("pim", "nok"), ("mint", "bank"), ("top", "bank"), ("ice", "bank"), ("fern", "ploy"),
             ("art", "ploy"), ("oat", "beam"), ("boy", "joy"), ("nam", "joy")]:
    t(lambda: d.update_org_member_manager(oid, u, m))

# ── ห้องแชททีม (ย้อนหลัง 3 วัน) ───────────────────────────
def room(name, owner, members, msgs):
    r = t(lambda: d.create_room(name, owner, members, org_id=oid))
    rid = r[0] if isinstance(r, tuple) else r
    for ago, hh, mm, u, text in msgs:
        mid = t(lambda: d.add_room_message(rid, u, text))
        if mid:
            t(lambda: sql("UPDATE room_messages SET timestamp=? WHERE id=?", utc(ago, hh, mm), mid))
    return rid

room("ทั้งบริษัท", "somchai", U, [
    (2, 8, 45, "kanya", "อรุณสวัสดิ์ค่ะทุกคน วันนี้แม่บ้านจะทำความสะอาดห้องประชุมใหญ่ช่วง 10 โมงนะคะ"),
    (2, 8, 51, "boy", "รับทราบครับ"),
    (2, 12, 5, "art", "ใครสั่งข้าวมันไก่ไว้ มารับที่โต๊ะหน้าลิฟต์ได้เลยครับ 🍗"),
    (1, 9, 2, "somchai", "สวัสดีครับ เดือนนี้ยอดขายทะลุเป้าแล้ว ขอบคุณทุกคนมากครับ ศุกร์นี้เลี้ยงหมูกระทะ"),
    (1, 9, 4, "mint", "เย้ ขอบคุณค่ะพี่สมชาย"),
    (1, 9, 6, "top", "ไปครับ ไม่พลาด"),
    (1, 9, 15, "kanya", "ใครไม่ทานหมูแจ้งพี่ในห้องนี้ได้นะคะ จะได้สั่งเมนูอื่นเผื่อ"),
    (1, 9, 18, "fern", "เฟิร์นไม่ทานเนื้อค่ะ ทานหมูได้"),
    (0, 8, 32, "beam", "แจ้งเตือน: Wi-Fi ชั้น 3 จะปิดปรับปรุง 12:00-12:30 นะครับ"),
    (0, 8, 40, "kanya", "ขอบคุณค่ะบีม"),
])
room("ทีมขาย", "bank", ["somchai", "bank", "mint", "top", "ice"], [
    (1, 10, 12, "bank", "สรุปลูกค้าที่ต้องตามสัปดาห์นี้: ธนาเทรดดิ้ง, ร้านกาแฟดอยสูง, คลินิกฟันยิ้มสวย"),
    (1, 10, 20, "mint", "ดอยสูงขอใบเสนอราคาฉบับแก้ เพิ่มป้ายหน้าร้านอีก 2 ชิ้นค่ะ"),
    (1, 10, 22, "bank", "ทำให้เลยมิ้นท์ ส่งให้พี่ดูก่อนบ่ายสาม"),
    (1, 15, 1, "mint", "ส่งใบเสนอราคา QT ให้พี่ในระบบแล้วค่ะ"),
    (0, 9, 10, "top", "ธนาเทรดดิ้งตอบรับแล้วครับ รอเซ็นสัญญาพรุ่งนี้"),
    (0, 9, 12, "bank", "เยี่ยมมาก 👏"),
    (0, 9, 30, "ice", "พี่ครับ ใบเสนอราคาต้องใส่ภาษีหัก ณ ที่จ่ายทุกใบไหมครับ"),
    (0, 9, 34, "bank", "เฉพาะลูกค้านิติบุคคลครับ ลองถาม AI ในระบบดูได้ มีคู่มืออยู่ในคลังความรู้"),
])
room("การตลาด", "ploy", ["somchai", "ploy", "fern", "art"], [
    (1, 11, 0, "ploy", "แคมเปญปีใหม่ ขออาร์ตเวิร์กชุดแรกวันพุธนะ"),
    (1, 11, 5, "fern", "ได้ค่ะ ทำโทนแดงทองไว้ 3 แบบ เดี๋ยวลงในไดรฟ์ให้ดู"),
    (0, 10, 2, "art", "คลิปรีวิวลูกค้าตัดเสร็จแล้วครับ ยาว 45 วิ"),
    (0, 10, 6, "ploy", "เยี่ยม ส่งให้ลูกค้าอนุมัติก่อนลงเพจนะ"),
])
room("บัญชีและการเงิน", "nok", ["somchai", "nok", "pim"], [
    (1, 14, 0, "nok", "ปิดงบเดือนนี้ภายในวันที่ 5 นะคะ ใบเสร็จค้างส่งให้ตามด้วย"),
    (0, 11, 20, "pim", "ตามใบเสร็จค่าน้ำมันฝ่ายขายครบแล้วค่ะ เหลือของฝ่ายปฏิบัติการ 3 ใบ"),
])
for ago, hh, mm, a, b, text in [(0, 9, 50, "kanya", "somchai", "พี่คะ เอกสารสัญญาจ้างน้องไอซ์ วางไว้บนโต๊ะแล้วนะคะ รอเซ็น"),
                                 (0, 10, 15, "nok", "somchai", "งบไตรมาสส่งเข้าอีเมลแล้วค่ะ ถ้าสะดวกนัดคุยพรุ่งนี้ได้ไหมคะ"),
                                 (1, 16, 40, "somchai", "bank", "แบงค์ เดือนหน้าลองตั้งเป้าเพิ่ม 10% ดูนะ")]:
    mid = t(lambda: d.save_dm(a, b, text, org_id=oid))
    if mid: t(lambda: sql("UPDATE private_messages SET timestamp=? WHERE id=?", utc(ago, hh, mm), mid))

# ── ประกาศ ฟีด ────────────────────────────────────────────
for ago, title, content, prio, by in [
    (9, "ปรับเวลาเข้างานช่วงปลายปี", "ตั้งแต่ 15 ธ.ค. เข้างาน 08:30 เลิก 17:00 เพื่อให้ทุกคนกลับบ้านทันช่วงรถติด", "normal", "kanya"),
    (4, "วันหยุดปีใหม่", "บริษัทหยุด 31 ธ.ค. ถึง 2 ม.ค. เปิดทำการ 3 ม.ค. ใครมีงานด่วนแจ้งหัวหน้าฝ่ายล่วงหน้า", "normal", "somchai"),
    (0, "ส่งใบเสร็จภายในวันที่ 5", "ฝ่ายบัญชีจะปิดงบเดือนนี้ ขอใบเสร็จและใบเบิกทุกใบภายในวันที่ 5 นะคะ ส่งผ่าน LINE หรืออัปโหลดในระบบได้เลย", "important", "nok"),
]:
    aid = t(lambda: d.create_org_announcement(oid, title, content, prio, by))
    if aid: t(lambda: sql("UPDATE org_announcements SET created_at=? WHERE id=?", utc(ago, 9, 0), aid))

def post(ago, hh, author, content, comments=(), likes=()):
    pid = t(lambda: d.add_post(content, author, org_id=oid))
    if isinstance(pid, dict): pid = pid.get("id")
    if not pid:
        c = _get_conn(); pid = c.execute("SELECT MAX(id) FROM posts").fetchone()[0]; c.close()
    t(lambda: sql("UPDATE posts SET timestamp=? WHERE id=?", utc(ago, hh, 0), pid))
    for i, (u, text) in enumerate(comments):
        cid = t(lambda: d.add_comment(pid, text, u))
        if cid: t(lambda: sql("UPDATE comments SET timestamp=? WHERE id=?", utc(ago, hh + 1 + i // 2, 10 + i * 7), cid))
    for u in likes:
        t(lambda: d.toggle_like(pid, u))

post(6, 10, "kanya", "ยินดีต้อนรับน้องไอซ์ พนักงานขายคนใหม่ของเรา เริ่มงานวันนี้ ฝากทุกคนช่วยดูแลด้วยนะคะ 🎉",
     [("bank", "ยินดีต้อนรับครับ"), ("mint", "ยินดีต้อนรับค่ะ มีอะไรถามได้เลย"), ("ice", "ขอบคุณครับทุกคน")], ["somchai", "bank", "mint", "top", "fern", "joy"])
post(4, 15, "ploy", "ผลแคมเปญเดือนนี้: ยอดเข้าชมเพจเพิ่ม 38% และได้ลูกค้าใหม่จากโฆษณา 12 ราย ขอบคุณทีมทุกคนค่ะ",
     [("somchai", "เยี่ยมมาก ทีมการตลาด"), ("art", "เดือนหน้าลุยต่อครับ")], ["somchai", "kanya", "fern", "art", "bank"])
post(2, 13, "joy", "ของเข้าคลังรอบใหม่แล้วนะคะ กระดาษ A4 หมึกพิมพ์ แฟ้ม ใครต้องการเบิกกรอกแบบฟอร์มในระบบได้เลย",
     [("nam", "ขอแฟ้มสีฟ้า 5 อันค่ะ")], ["kanya", "nam"])
post(1, 17, "beam", "ทิป: ถามแชท AI ได้เลยว่า \"ขั้นตอนเบิกค่าเดินทางทำยังไง\" ระบบจะตอบจากคู่มือในคลังความรู้ พร้อมบอกว่ามาจากไฟล์ไหน",
     [("ice", "ลองแล้วครับ สะดวกมาก")], ["somchai", "ice", "top", "pim"])
post(0, 9, "somchai", "ขอบคุณทุกคนที่ช่วยกันจนยอดขายทะลุเป้า ศุกร์นี้ 18:00 เลี้ยงหมูกระทะร้านประจำนะครับ 🥩",
     [("mint", "เย้"), ("top", "ไปแน่นอนครับ"), ("fern", "ขอบคุณค่ะพี่")], ["kanya", "nok", "bank", "mint", "top", "ploy", "fern", "art", "beam", "joy"])

# ── ปฏิทินและงาน ──────────────────────────────────────────
def sch(user, title, n, cat, time="09:00", status="todo", public=0, desc=""):
    return t(lambda: d.add_schedule(user, title, day(n), description=desc, category=cat, start_time=time,
                                    is_public=public, status=status, org_id=oid))

for args in [
    ("somchai", "ประชุมผู้บริหารประจำสัปดาห์", 0, "Meeting", "10:00", "todo", 1),
    ("somchai", "อนุมัติงบการตลาดปีหน้า", 0, "Task", "13:00"),
    ("somchai", "โทรหาคุณธนา เรื่องสัญญา", 0, "Task", "15:30"),
    ("somchai", "ตรวจรายงานภาษีเดือนนี้", -2, "Task", "09:00"),
    ("somchai", "เซ็นสัญญาจ้างพนักงานใหม่", -1, "Task", "11:00", "done"),
    ("somchai", "สรุปผลประเมินทีมขาย", -3, "Task", "16:00", "done"),
    ("somchai", "นัดลูกค้า ธนาเทรดดิ้ง เซ็นสัญญา", 1, "Meeting", "10:30", "todo", 1),
    ("somchai", "ประชุมทีมขายรายเดือน", 2, "Meeting", "14:00", "todo", 1),
    ("somchai", "เตรียมสไลด์ประชุมผู้ถือหุ้น", 3, "Task", "09:00"),
    ("somchai", "เลี้ยงหมูกระทะทั้งบริษัท", (4 - TODAY.weekday()) % 7 or 7, "Event", "18:00", "todo", 1),
    ("somchai", "อบรมความปลอดภัยข้อมูล", 6, "Event", "13:00", "todo", 1),
    ("somchai", "ส่งเอกสารต่ออายุใบอนุญาต", 5, "Task", "10:00"),
    ("somchai", "ทบทวนสัญญาเช่าสำนักงาน", 9, "Task", "10:00"),
    ("kanya", "สัมภาษณ์ผู้สมัครตำแหน่งกราฟิก", 1, "Meeting", "14:00", "todo", 1),
    ("bank", "เยี่ยมลูกค้า คลินิกฟันยิ้มสวย", 2, "Meeting", "11:00", "todo", 1),
    ("ploy", "ถ่ายทำคลิปแคมเปญปีใหม่", 3, "Event", "09:30", "todo", 1),
    ("nok", "ปิดงบประจำเดือน", 5, "Task", "17:00", "todo", 1),
]:
    sch(*args)

# ── กระดานงาน ─────────────────────────────────────────────
board = t(lambda: d.kanban_get_board(oid)) or []
cols = [c.get("id") for c in board]
if len(cols) >= 3:
    for col, title, desc, prio, who, due, labels in [
        (0, "ออกแบบโบรชัวร์สินค้าใหม่", "ขนาด A5 พับ 3 ใช้ภาพจากการถ่ายรอบล่าสุด", "high", "fern", 3, "การตลาด"),
        (0, "อัปเดตราคาในเว็บไซต์", "ราคาใหม่เริ่ม 1 ม.ค.", "medium", "oat", 6, "ไอที"),
        (0, "สั่งกระดาษ A4 และหมึก", "", "low", "nam", 2, "จัดซื้อ"),
        (0, "เตรียมของขวัญปีใหม่ลูกค้า VIP", "12 ชุด งบชุดละ 800 บาท", "medium", "kanya", 8, "ลูกค้า"),
        (1, "ใบเสนอราคา ร้านกาแฟดอยสูง ฉบับแก้", "เพิ่มป้ายหน้าร้าน 2 ชิ้น", "high", "mint", 0, "ขาย"),
        (1, "ตัดคลิปรีวิวลูกค้า", "ยาว 45 วิ ใส่ซับไทย", "medium", "art", 1, "การตลาด"),
        (1, "ย้ายอีเมลบริษัทไประบบใหม่", "ทำนอกเวลางาน", "high", "beam", -1, "ไอที"),
        (1, "นับสต็อกสิ้นเดือน", "", "medium", "joy", 1, "คลัง"),
        (2, "ปิดงบเดือนที่แล้ว", "", "high", "nok", -4, "บัญชี"),
        (2, "ต้อนรับพนักงานใหม่", "บัญชีผู้ใช้ อุปกรณ์ บัตรพนักงาน", "medium", "kanya", -6, "บุคคล"),
        (2, "ส่งของลูกค้า ธนาเทรดดิ้ง ล็อตแรก", "", "medium", "boy", -2, "ส่งของ"),
    ]:
        t(lambda: d.kanban_add_card(cols[col], title, desc, prio, who, day(due), labels, "", "somchai", 1 if col == 2 else 0))

# ── ลงเวลา 2 สัปดาห์ ──────────────────────────────────────
def clock(u, date, tin, tout=None):
    st = "late" if tin > "08:45" else "on_time"
    t(lambda: d.record_attendance(u, oid, "check_in", status=st, custom_date=str(date), custom_time=tin + ":00",
                                  address="สำนักงานใหญ่ สุขุมวิท"))
    if tout:
        t(lambda: d.record_attendance(u, oid, "check_out", status="on_time", custom_date=str(date), custom_time=tout + ":00",
                                      address="สำนักงานใหญ่ สุขุมวิท"))

ON_LEAVE_TODAY = {"pim", "top"}
for date in workdays_back(10):
    for u in U:
        if random.random() < 0.06:
            continue
        late = random.random() < (0.35 if u in ("ice", "art") else 0.1)
        h, m = (8, random.randint(46, 59)) if late else (random.choice([7, 8, 8, 8]), random.randint(5, 44))
        if late and random.random() < 0.4: h, m = 9, random.randint(0, 25)
        clock(u, date, f"{h:02d}:{m:02d}", f"{random.choice([17, 17, 17, 18, 18, 19]):02d}:{random.randint(0, 50):02d}")
if True:   # วันนี้นับเป็นวันทำงานเสมอ จะได้เห็นทีมลงเวลา
    for u in U:
        if u in ON_LEAVE_TODAY or u == "somchai" or random.random() < 0.12:
            continue   # สมชายยังไม่ได้ลงเวลา จะได้ลองกดเอง
        late = random.random() < 0.15
        clock(u, TODAY, f"08:{random.randint(46, 59) if late else random.randint(5, 44):02d}")

# ── ลา ───────────────────────────────────────────────────
for u, kind, s, e, why, status, by in [
    ("pim", "sick", 0, 0, "เป็นไข้หวัด มีใบรับรองแพทย์", "approved", "nok"),
    ("top", "personal", 0, 1, "พาแม่ไปโรงพยาบาลต่างจังหวัด", "approved", "bank"),
    ("mint", "vacation", 7, 9, "ไปเที่ยวเชียงใหม่กับครอบครัว", "pending", None),
    ("fern", "vacation", 12, 13, "กลับบ้านต่างจังหวัด", "pending", None),
    ("boy", "sick", -5, -5, "ปวดท้อง", "approved", "joy"),
    ("art", "personal", -8, -8, "ติดต่อราชการ", "rejected", "ploy"),
    ("oat", "vacation", 20, 24, "ลาพักร้อนช่วงปีใหม่", "pending", None),
]:
    lid = t(lambda: d.create_leave_request(u, kind, day(s), day(e), why, org_id=oid))
    if isinstance(lid, dict): lid = lid.get("id")
    if lid and by: t(lambda: d.update_leave_status(lid, status, by, ""))

# ── ลูกค้า ดีล ใบเสนอราคา ─────────────────────────────────
CUST = [
    ("คุณวิภา ทองคำ", "ร้านกาแฟดอยสูง", "081-234-5678", "เชียงใหม่", ["ร้านอาหาร"]),
    ("คุณธนา เจริญผล", "บริษัท ธนาเทรดดิ้ง จำกัด", "02-118-4400", "บางนา กรุงเทพฯ", ["นิติบุคคล", "VIP"]),
    ("คุณอรพรรณ ดีไซน์", "อรพรรณดีไซน์สตูดิโอ", "089-765-4321", "อารีย์ กรุงเทพฯ", ["SME"]),
    ("ทพ.ศิริพร ยิ้มแย้ม", "คลินิกฟันยิ้มสวย", "02-555-0101", "ลาดพร้าว กรุงเทพฯ", ["คลินิก"]),
    ("คุณประเสริฐ ก่อสร้าง", "หจก. ประเสริฐการช่าง", "086-111-2233", "นนทบุรี", ["นิติบุคคล"]),
    ("คุณมาลี สวนผัก", "มาลีออร์แกนิกฟาร์ม", "087-444-9090", "นครปฐม", ["SME"]),
    ("คุณกิตติ โรจน์", "โรงแรมริมน้ำ บูทีค", "02-433-7788", "ท่าเตียน กรุงเทพฯ", ["โรงแรม", "VIP"]),
    ("คุณสุดา ใจงาม", "สุดาเบเกอรี่", "092-345-6789", "บางกะปิ กรุงเทพฯ", ["ร้านอาหาร"]),
    ("คุณวีระ ยนต์", "อู่วีระยนต์", "081-999-1212", "รังสิต ปทุมธานี", ["SME"]),
    ("คุณนภา ฟ้าใส", "โรงเรียนอนุบาลฟ้าใส", "02-987-6543", "บางแค กรุงเทพฯ", ["การศึกษา"]),
    ("คุณเอกชัย พาณิชย์", "บริษัท เอกชัยพาณิชย์ จำกัด", "02-222-3344", "สาทร กรุงเทพฯ", ["นิติบุคคล"]),
    ("คุณรัตนา ฟิตเนส", "ฟิตแอนด์เฟิร์มยิม", "095-678-1234", "ทองหล่อ กรุงเทพฯ", ["SME"]),
]
cid = {}
for name, comp, phone, addr, tags in CUST:
    cid[comp] = t(lambda: d.crm_customer_create(oid, dict(name=name, company=comp, phone=phone, address=addr, tags=tags,
                                                          email="contact@" + str(abs(hash(comp)) % 9999) + ".example", created_by="bank")))
for comp, title, value, stage, prob, close, who in [
    ("บริษัท ธนาเทรดดิ้ง จำกัด", "ออกแบบบูธงานแสดงสินค้า", 185000, "won", 100, 1, "top"),
    ("ร้านกาแฟดอยสูง", "ป้ายร้านและเมนูใหม่", 42800, "proposal", 70, 5, "mint"),
    ("คลินิกฟันยิ้มสวย", "เว็บไซต์และระบบนัดหมาย", 95000, "negotiation", 60, 10, "bank"),
    ("โรงแรมริมน้ำ บูทีค", "ถ่ายภาพห้องพักทั้งหมด", 68000, "qualified", 40, 20, "bank"),
    ("สุดาเบเกอรี่", "บรรจุภัณฑ์ใหม่", 35000, "lead", 20, 30, "ice"),
    ("ฟิตแอนด์เฟิร์มยิม", "แคมเปญโซเชียล 3 เดือน", 120000, "proposal", 50, 14, "mint"),
    ("บริษัท เอกชัยพาณิชย์ จำกัด", "รายงานประจำปี", 54000, "lost", 0, -3, "top"),
]:
    did = t(lambda: d.crm_deal_create(oid, dict(customer_id=cid.get(comp), title=title, value=value, stage=stage,
                                                probability=prob, expected_close=day(close), assigned_to=who, created_by="bank")))
    t(lambda: d.crm_activity_add(oid, dict(deal_id=did, customer_id=cid.get(comp), type="call",
                                          content=f"โทรคุยเรื่อง{title} ลูกค้าสนใจ", created_by=who)))

QNO = {}
def quote(kind, comp, cust, items, status, ago, who, wht=0):
    # เลขที่เรียงตามวันที่ออกเอกสาร เหมือนออกจริงทีละใบ
    when = TODAY - dt.timedelta(days=ago); pre = ("INV" if kind == "invoice" else "QT") + when.strftime("%Y%m")
    QNO[pre] = QNO.get(pre, 0) + 1
    sub = sum(q * p for _, q, p in items)
    vat = round(sub * 0.07, 2); w = round(sub * wht / 100, 2)
    qid = t(lambda: d.quotation_create(oid, dict(type=kind, customer_name=cust, customer_company=comp, customer_phone="02-000-0000",
        quotation_no=f"{pre}{QNO[pre]:03d}", items=[dict(name=n, qty=q, price=p) for n, q, p in items], subtotal=sub, vat_rate=7, vat_amount=vat, wht_rate=wht,
        wht_amount=w, total=round(sub + vat - w, 2), status=status, valid_until=day(30 - ago), created_by=who)))
    if qid: t(lambda: sql("UPDATE quotations SET created_at=? WHERE id=?", utc(ago, 10, 0), qid))

quote("invoice", "อรพรรณดีไซน์สตูดิโอ", "คุณอรพรรณ ดีไซน์", [("ถ่ายภาพสินค้า", 30, 750)], "paid", 15, "nok")
quote("quotation", "บริษัท เอกชัยพาณิชย์ จำกัด", "คุณเอกชัย พาณิชย์", [("ออกแบบรายงานประจำปี", 1, 54000)], "rejected", 12, "top", 3)
quote("quotation", "บริษัท ธนาเทรดดิ้ง จำกัด", "คุณธนา เจริญผล", [("ออกแบบบูธ 3x6 เมตร", 1, 120000), ("ผลิตและติดตั้ง", 1, 45000), ("ป้ายไวนิล", 4, 5000)], "approved", 9, "top", 3)
quote("quotation", "มาลีออร์แกนิกฟาร์ม", "คุณมาลี สวนผัก", [("โลโก้และฉลาก", 1, 18000)], "approved", 7, "ice")
quote("quotation", "ฟิตแอนด์เฟิร์มยิม", "คุณรัตนา ฟิตเนส", [("ดูแลเพจ 3 เดือน", 3, 30000), ("ถ่ายคลิปสั้น", 6, 5000)], "sent", 4, "mint")
quote("invoice", "บริษัท ธนาเทรดดิ้ง จำกัด", "คุณธนา เจริญผล", [("งวดที่ 1 ออกแบบบูธ", 1, 92500)], "sent", 1, "nok", 3)
quote("quotation", "ร้านกาแฟดอยสูง", "คุณวิภา ทองคำ", [("ป้ายหน้าร้าน", 2, 12500), ("ออกแบบเมนู", 1, 8000), ("พิมพ์เมนู", 20, 245)], "sent", 1, "mint")
quote("quotation", "คลินิกฟันยิ้มสวย", "ทพ.ศิริพร ยิ้มแย้ม", [("เว็บไซต์ 8 หน้า", 1, 65000), ("ระบบนัดหมายออนไลน์", 1, 30000)], "draft", 0, "bank", 3)

# ── ใบเสร็จใน Drive (ยอดการเงิน) ───────────────────────────
for ago, fname, cat, amt, summ, who in [
    (1, "ใบเสร็จ_ปตท_สาขาบางนา.jpg", "ค่าน้ำมัน", 1500, "น้ำมันรถไปพบลูกค้า", "top"),
    (1, "ใบเสร็จ_ข้าวกล่องประชุม.jpg", "ค่าอาหาร", 1250, "อาหารกลางวันประชุมลูกค้า 10 กล่อง", "kanya"),
    (2, "ใบกำกับภาษี_OfficeMate.pdf", "วัสดุสำนักงาน", 4380, "กระดาษ หมึก แฟ้ม", "nam"),
    (3, "ใบเสร็จ_Grab_ไปธนาเทรดดิ้ง.jpg", "ค่าเดินทาง", 286, "แท็กซี่ไปเซ็นสัญญา", "bank"),
    (4, "ใบแจ้งหนี้_ค่าไฟ_พ.ย.pdf", "สาธารณูปโภค", 8920, "ค่าไฟสำนักงานเดือน พ.ย.", "nok"),
    (5, "ใบเสร็จ_Facebook_Ads.pdf", "ค่าโฆษณา", 15000, "โฆษณาแคมเปญปลายปี", "ploy"),
    (6, "ใบเสร็จ_ค่าเช่าสำนักงาน.pdf", "ค่าเช่า", 45000, "ค่าเช่าเดือน ธ.ค.", "nok"),
    (8, "ใบเสร็จ_ร้านอุปกรณ์ไอที.jpg", "อุปกรณ์ไอที", 3290, "เมาส์และคีย์บอร์ด 2 ชุด", "beam"),
    (9, "ใบเสร็จ_ปตท_รังสิต.jpg", "ค่าน้ำมัน", 1200, "ส่งของลูกค้า", "boy"),
]:
    t(lambda: d.add_drive_log(fname, cat, amt, day(-ago), summ, "https://drive.google.com/", who, oid))
for ago, who, title, amt in [(0, "top", "เบิกค่าน้ำมันไปพบลูกค้า", 1500), (1, "art", "ซื้อไมค์ไร้สายสำหรับถ่ายคลิป", 2490), (3, "nam", "ค่าส่งเอกสารด่วน", 180)]:
    t(lambda: __import__("db.org_features", fromlist=["x"]).create_request(oid, who, title, amt, "expense", ""))

# ── คลังความรู้: หมวด เอกสาร วิกิ ───────────────────────────
cats = {}
for name, desc in [("นโยบายบริษัท", "ระเบียบ สวัสดิการ วันลา"), ("คู่มือการทำงาน", "ขั้นตอนเบิกจ่าย ขาย ส่งของ"),
                   ("การขายและลูกค้า", "ราคา แคตตาล็อก สัญญา"), ("ไอทีและความปลอดภัย", "รหัสผ่าน Wi-Fi อุปกรณ์")]:
    cats[name] = t(lambda: d.add_category(name, desc, created_by="somchai", org_id=oid))
    if isinstance(cats[name], tuple): cats[name] = cats[name][0]

import rag_engine
DOCS = [
    ("ระเบียบการลาและวันหยุด 2569.pdf", "นโยบายบริษัท", 7, 284_000, "ลาป่วยได้ 30 วันต่อปี ลากิจ 6 วัน ลาพักร้อน 10 วันหลังผ่านทดลองงาน แจ้งล่วงหน้า 3 วันผ่านระบบ"),
    ("คู่มือพนักงานใหม่.pdf", "นโยบายบริษัท", 12, 1_520_000, "เวลาทำงาน 08:30-17:00 การแต่งกาย สวัสดิการ ประกันสุขภาพ ผู้ติดต่อแต่ละฝ่าย"),
    ("ขั้นตอนเบิกค่าใช้จ่าย.docx", "คู่มือการทำงาน", 5, 96_000, "ถ่ายรูปใบเสร็จส่งใน LINE หรืออัปโหลดในระบบ หัวหน้าอนุมัติ ฝ่ายบัญชีโอนทุกวันที่ 15 และ 30"),
    ("ขั้นตอนออกใบเสนอราคาและใบแจ้งหนี้.pdf", "คู่มือการทำงาน", 3, 410_000, "ลูกค้านิติบุคคลหักภาษี ณ ที่จ่าย 3% สำหรับค่าบริการ ใบเสนอราคามีอายุ 30 วัน"),
    ("ราคากลางบริการ 2569.xlsx", "การขายและลูกค้า", 2, 58_000, "ออกแบบโลโก้ 18,000 บาท เว็บไซต์เริ่มต้น 45,000 บาท ดูแลเพจเดือนละ 30,000 บาท"),
    ("แคตตาล็อกผลงาน 2569.pdf", "การขายและลูกค้า", 1, 8_900_000, "รวมผลงานออกแบบบูธ ป้าย บรรจุภัณฑ์ และเว็บไซต์ของลูกค้า"),
    ("นโยบายรหัสผ่านและการใช้อุปกรณ์.pdf", "ไอทีและความปลอดภัย", 9, 132_000, "รหัสผ่านอย่างน้อย 12 ตัว เปลี่ยนทุก 90 วัน ห้ามติดตั้งโปรแกรมเอง"),
    ("สรุปประชุมผู้บริหาร พ.ย..docx", "คู่มือการทำงาน", 4, 41_000, "เป้ายอดขายไตรมาสหน้า 3.2 ล้านบาท เปิดรับพนักงานขายเพิ่ม 2 ตำแหน่ง"),
]
updir = Path("data/uploads"); updir.mkdir(parents=True, exist_ok=True)
def put_docs():
    meta = rag_engine._load_meta()
    for i, (name, cat, ago, size, text) in enumerate(DOCS):
        p = updir / f"demo_{i}{Path(name).suffix}"
        p.write_text(text, encoding="utf-8")
        meta[f"demo{i:03d}"] = {"name": name, "path": str(p.resolve()), "chunks": max(1, size // 40_000), "size": size,
            "type": Path(name).suffix.lstrip("."), "department": "General", "category_id": cats.get(cat), "organization_id": oid,
            "status": "ready", "api_key_status": "demo", "timestamp": (NOW - dt.timedelta(days=ago)).isoformat(),
            "uploaded_at": (NOW - dt.timedelta(days=ago)).isoformat()}
    rag_engine._save_meta(meta)
t(put_docs)

for title, content, cat, by in [
    ("วิธีขอลาผ่านระบบ", "## ขั้นตอน\n1. เปิดเมนู **ลงเวลาเข้างาน** แล้วเลือกแท็บ *ขอลา*\n2. เลือกประเภทการลาและวันที่\n3. ใส่เหตุผลสั้นๆ แล้วกดส่ง\n\nหัวหน้าจะได้รับแจ้งเตือนทันที และคุณจะเห็นผลในหน้าเดียวกัน", "นโยบายบริษัท", "kanya"),
    ("รหัส Wi-Fi และเครื่องพิมพ์", "## Wi-Fi\n- พนักงาน: **Baitong-Staff**\n- แขก: **Baitong-Guest** (ขอรหัสที่ธุรการ)\n\n## เครื่องพิมพ์\nชั้น 2 ข้างห้องประชุมเล็ก เพิ่มเครื่องพิมพ์ชื่อ *HP-2F*", "ไอทีและความปลอดภัย", "beam"),
    ("เช็กลิสต์ส่งของให้ลูกค้า", "- [ ] ตรวจรายการกับใบส่งของ\n- [ ] ถ่ายรูปกล่องก่อนส่ง\n- [ ] ให้ลูกค้าเซ็นรับ\n- [ ] อัปโหลดใบเซ็นรับเข้าระบบภายในวันนั้น", "คู่มือการทำงาน", "joy"),
    ("น้ำเสียงในการตอบแชทลูกค้า", "สุภาพ เป็นกันเอง ตอบภายใน 15 นาทีในเวลางาน ลงท้ายด้วย *ค่ะ/ครับ* เสมอ ถ้าไม่แน่ใจเรื่องราคาให้แจ้งว่าจะให้ฝ่ายขายติดต่อกลับ", "การขายและลูกค้า", "ploy"),
]:
    wid = t(lambda: d.wiki_create_page(title, content, by, cats.get(cat), oid))

# ── มื้อเที่ยง ประชุม แจ้งเตือน แชท AI ──────────────────────
for name, kind, loc in [("ข้าวมันไก่ประตูน้ำ", "ข้าวมันไก่", "ซอยข้างตึก"), ("ก๋วยเตี๋ยวเรือป้าแดง", "ก๋วยเตี๋ยว", "ตลาดหน้าออฟฟิศ"),
                        ("ส้มตำนัว", "อีสาน", "ชั้น 1"), ("ข้าวแกงแม่ศรี", "ข้าวแกง", "หลังตึก"), ("ผัดไทยโบราณ", "เส้น", "ทางเดินรถไฟฟ้า"),
                        ("สุกี้จานด่วน", "สุกี้", "ห้างฝั่งตรงข้าม"), ("ข้าวขาหมูเจ๊หมวย", "ข้าวขาหมู", "ตลาดหน้าออฟฟิศ"),
                        ("สลัดเฮลตี้", "สลัด", "ชั้น 1"), ("ราเมงซากุระ", "ญี่ปุ่น", "ห้างฝั่งตรงข้าม"), ("กะเพราถาดร้อน", "ตามสั่ง", "ซอยข้างตึก")]:
    t(lambda: d.add_lunch_place(name, kind, loc, "kanya"))

t(lambda: d.meeting_note_create(oid, dict(title="ประชุมผู้บริหารประจำสัปดาห์", meeting_date=day(-7), created_by="somchai",
    participants="สมชาย, กัญญา, นก, แบงค์, พลอย",
    summary="ยอดขายเดือนนี้ 2.8 ล้านบาท เกินเป้า 12% ฝ่ายการตลาดขอเพิ่มงบโฆษณาช่วงปีใหม่ ฝ่ายบุคคลเปิดรับพนักงานขาย 2 ตำแหน่ง",
    action_items=[{"task": "ส่งแผนงบการตลาดปีหน้า", "owner": "พลอย", "due": day(0)}, {"task": "ประกาศรับสมัครงาน", "owner": "กัญญา", "due": day(-3)}],
    transcript="สมชาย: เริ่มประชุมครับ ...")))
t(lambda: d.meeting_note_create(oid, dict(title="คุยงานลูกค้า ธนาเทรดดิ้ง", meeting_date=day(-2), created_by="bank",
    participants="แบงค์, ท็อป, คุณธนา", summary="ลูกค้าตกลงแบบบูธที่ 2 ขอปรับสีโลโก้ให้เข้มขึ้น ส่งมอบก่อนงานแสดงสินค้า 3 วัน",
    action_items=[{"task": "แก้แบบตามคอมเมนต์", "owner": "เฟิร์น", "due": day(1)}])))

import notification_db as n
for u, kind, title, msg in [
    ("somchai", "system", "คำขอลาใหม่", "มิ้นท์ อารีย์ ขอลาพักร้อน 3 วัน"),
    ("somchai", "system", "คำขอลาใหม่", "เฟิร์น ชลธาร ขอลาพักร้อน 2 วัน"),
    ("somchai", "system", "คำขอเบิกเงิน", "ท็อป ศักดิ์ดี ขอเบิกค่าน้ำมัน 1,500 บาท"),
    ("somchai", "mention", "กัญญา กล่าวถึงคุณ", "พี่คะ เอกสารสัญญาจ้างน้องไอซ์ วางไว้บนโต๊ะแล้วนะคะ"),
    ("somchai", "comment", "มีความคิดเห็นใหม่", "มิ้นท์ อารีย์ แสดงความคิดเห็นในโพสต์ของคุณ"),
    ("somchai", "like", "มีคนถูกใจโพสต์ของคุณ", "10 คนถูกใจโพสต์ของคุณ"),
]:
    t(lambda: n.add_notification(u, kind, title, msg))

for ago, q, a in [
    (3, "ลาพักร้อนได้กี่วันต่อปี", "ตามระเบียบการลาและวันหยุด 2569 พนักงานลาพักร้อนได้ 10 วันต่อปี หลังผ่านทดลองงาน และต้องแจ้งล่วงหน้า 3 วันผ่านระบบ"),
    (1, "ลูกค้านิติบุคคลต้องหักภาษี ณ ที่จ่ายเท่าไหร่", "ค่าบริการหัก 3% ตามคู่มือขั้นตอนออกใบเสนอราคาและใบแจ้งหนี้ ระบบใส่ให้อัตโนมัติเมื่อเลือกลูกค้าที่เป็นนิติบุคคล"),
    (0, "สรุปยอดค่าใช้จ่ายสัปดาห์นี้ให้หน่อย", "สัปดาห์นี้มีใบเสร็จ 7 ใบ รวม 76,336 บาท มากที่สุดคือค่าเช่าสำนักงาน 45,000 บาท รองลงมาคือค่าโฆษณา 15,000 บาท"),
]:
    for role, text, mm in [("user", q, 0), ("assistant", a, 1)]:
        mid = t(lambda: d.save_message(role, text, None, "somchai", oid))
        if mid: t(lambda: sql("UPDATE messages SET timestamp=? WHERE id=?", utc(ago, 11, mm), mid))
c = _get_conn(); c.execute("UPDATE messages SET organization_id=? WHERE username='somchai'", (oid,)); c.commit(); c.close()

print("demo org", oid, "users", len(U))
