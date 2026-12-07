window.posted=[];window._f=window._f||window.fetch;
const D=(id,name,mimeType)=>({id,name,mimeType,webViewLink:'https://drive.google.com/file/d/'+id,modifiedTime:'2026-12-01T03:00:00Z'});
const MEET={id:1,title:'ประชุมทีมขายประจำเดือน',meeting_date:'2026-12-01',participants:'สมชาย, นก',summary:'ยอดขายเดือนพฤศจิกายนเกินเป้า 12% ทีมตกลงจัดโปรโมชั่นปีใหม่และเร่งตามลูกค้ารายใหญ่สามราย\nงบโฆษณาเท่าเดิม',action_items:[{task:'ส่งใบเสนอราคาให้ร้านกาแฟดอยสูง',assignee:'นก',due:'5 ธ.ค.'},{task:'ทำภาพโปรโมชั่น',assignee:'พลอย'}],transcript:'สมชาย: เริ่มประชุมครับ'};
window.M={
'/api/meetings':{ok:true,meetings:[MEET]},'/api/meetings/1':{ok:true,meeting:MEET},
'/api/kb/compare':{ok:true,comparison:'**เหมือนกัน** ทั้งสองไฟล์'},'/api/summary/generate':{ok:true,summary:'สรุปทดสอบ',keywords:['วันลา'],refs:['คู่มือ.pdf']},
'/api/kb/crawl-preview':{ok:true,data:{title:'เว็บตัวอย่าง',url:'https://example.com',word_count:120,preview_text:'ข้อความจากเว็บ'}}};
window.fetch=(u,o)=>{const k=String(u).split('?')[0], J=x=>Promise.resolve(new Response(JSON.stringify(x),{headers:{'Content-Type':'application/json'}}));
if(M[k])return J(M[k]);
if(k==='/api/chat')return Promise.resolve(new Response('data: {"content":"คำตอบทดสอบ"}\n\n'));
if(k==='/api/drive/contents')return J({ok:true,folder_name:'งานปี 2569',items:String(u).includes('f1')?[]:[D('f1',"งาน 'ใหม่'",'application/vnd.google-apps.folder'),D('a','งบประมาณปี 2569.xlsx','application/vnd.google-apps.spreadsheet'),D('b','สัญญาเช่าสำนักงาน.pdf','application/pdf')]});
if(/api\/(drive\/(rename|delete)|reply-assistant|meetings\/)/.test(k)){posted.push([k,typeof o.body==='string'?JSON.parse(o.body):o.body]);return J({ok:true,draft:'ร่างทดสอบ',tips:'ตอบเร็วช่วยปิดการขาย'})}
return _f(u,o)};
