// Phase 4: money and customers. Expense data is faked by mock4.js, because the test app has no Google account.
const out=[]; const w=ms=>new Promise(r=>setTimeout(r,ms)); const q=s=>document.querySelector(s); const txt=s=>q(s)?.innerText||'';
const step=async(n,f)=>{try{const r=await f(); out.push((r===true?'PASS ':'FAIL ')+n+(r===true?'':' :: '+JSON.stringify(r)))}catch(e){out.push('FAIL '+n+' :: '+e.message)}};
const inp=(el,v)=>{el.value=v; el.dispatchEvent(new Event('input',{bubbles:true}));};
const saved=[]; HTMLAnchorElement.prototype.click=function(){saved.push(this.download||this.href)};
// expenses
showView('dashboard'); await w(1500);
await step('รายจ่าย: แสดงรายการ',async()=>document.querySelectorAll('#expList .ui-row').length===4 && !txt('#expList').includes('[object') && q('#expList b b')===null);
await step('รายจ่าย: ค้นหา',async()=>{inp(filterSearch,'ไปรษณีย์'); const n=document.querySelectorAll('#expList .ui-row').length; inp(filterSearch,''); return n===1});
await step('รายจ่าย: กรองวันที่',async()=>{filterDate.value='2026-11-15'; applyAllFilters(); const n=document.querySelectorAll('#expList .ui-row').length; filterDate.value=''; applyAllFilters(); return n===1});
await step('รายจ่าย: เรียงเก่าก่อน',async()=>{filterSortOrder.value='old'; applyAllFilters(); const t=txt('#expList .ui-row b'); filterSortOrder.value='new'; applyAllFilters(); return t.includes('ไปรษณีย์')});
await step('รายจ่าย: แก้ไขแล้วบันทึก',async()=>{openExpense(0); const e=expForm.elements; inp(e.vat_amount,'750'); const net=e.net_amount.value; btnSaveExpense.click(); await w(600); const p=posted.pop(); return net==='10750.00' && p[1].fields.date==='02/12/2026' && !('branch' in p[1].fields) && p[1].fields.merchant==='ร้านวัสดุก่อสร้างไทยเจริญ' && !('receiver' in p[1].fields) && editExpenseModal.classList.contains('hidden') || [net,p]});
await step('รายจ่าย: ใบสำคัญจ่าย',async()=>{window.open=()=>({}); q('.exp-month .ui-check input').click(); const t=batchPVBtn.textContent; batchPVBtn.click(); await w(500); const p=posted.pop(); return t.includes('2') && p[1].items.length===2});
await step('รายจ่าย: ย้ายชีต',async()=>{switchTab('unclear'); openMoveModal(0); moveSubmitBtn.click(); await w(500); const p=posted.pop(); return p[1].from_sheet==='ใบเสร็จ/ใบกำกับภาษี' && p[1].to_sheet==='สลิปโอนเงิน' && moveModal.classList.contains('hidden')});
await step('รายจ่าย: ลบ',async()=>{switchTab('all'); openExpense(1); await deleteExpenseRow(); const p=posted.pop(); return p[0].includes('delete') && p[1].row_index===3});
await step('รายจ่าย: ดาวน์โหลด Excel',async()=>{saved.length=0; downloadFullExcel(); for(let i=0;i<40&&!saved.length;i++) await w(250); return saved[0]?.startsWith('expenses_')||saved});
// replacement receipt from an expense
await step('ใบแทน: เติมจากรายจ่าย',async()=>{openExpense(0); document.querySelectorAll('#editExpenseModal footer button')[1].click(); await w(900); const t=txt('#docReplacement .paper'); return t.includes('IV2026/02') && t.includes('10,700.00') && t.includes('หนึ่งหมื่นเจ็ดร้อยบาทถ้วน') && t.includes('บริษัท ตัวอย่าง')});
await step('ใบแทน: เหตุผลอื่น',async()=>{const e=docReplacement.elements; e.reason.value='อื่นๆ'; inp(e.reason_text,'ไฟไหม้'); return txt('#docReplacement .paper').includes('ไฟไหม้')});
await step('ใบแทน: สร้าง PDF',async()=>{const b=await html2pdf().set({jsPDF:{unit:'mm',format:'a4'}}).from(q('#docReplacement .paper')).toPdf().get('pdf'); return b.internal.getNumberOfPages()===1||b.internal.getNumberOfPages()});
await step('จำนวนเงินเป็นตัวอักษร',async()=>{const t=[0,1,11,21,101,1000000,2500021.5].map(thaiBahtText).join('|'); return t==='ศูนย์บาทถ้วน|หนึ่งบาทถ้วน|สิบเอ็ดบาทถ้วน|ยี่สิบเอ็ดบาทถ้วน|หนึ่งร้อยเอ็ดบาทถ้วน|หนึ่งล้านบาทถ้วน|สองล้านห้าแสนยี่สิบเอ็ดบาทห้าสิบสตางค์'||t});
// quotations
showView('quotation'); await w(900);
const n0=_qtList.length;
await step('ใบเสนอราคา: สร้าง',async()=>{openQuotationModal(); const e=qtForm.elements; e.customer_name.value='ลูกค้า <i>x</i>'; const r=q('#qtForm .item-row:not(.head)'); r.querySelector('[data-k=name]').value='งานออกแบบ'; r.querySelector('[data-k=qty]').value=2; inp(r.querySelector('[data-k=price]'),'1000'); const t=txt('#qtTotals'); q('#qtForm footer .main').click(); await w(900); return t.includes('2,140.00') && _qtList.length===n0+1 && txt('#quotation-list').includes('<i>x</i>')||t});
await step('ใบเสนอราคา: แก้ไข ข้อมูลเดิมไม่หาย',async()=>{const x=_qtList.find(a=>a.customer_name.includes('<i>')); openQuotationModal(x.id); const ok=qtForm.elements.customer_name.value===x.customer_name && itemsRead(qtForm)[0].name==='งานออกแบบ'; itemAdd(q('#qtForm .ui-link')); const r=[...document.querySelectorAll('#qtForm .item-row')].pop(); r.querySelector('[data-k=name]').value='ติดตั้ง'; inp(r.querySelector('[data-k=price]'),'500'); q('#qtForm footer .main').click(); await w(900); const y=_qtList.find(a=>a.id===x.id); return ok && y.items.length===2 && y.total===2675||y});
await step('ใบเสนอราคา: เปลี่ยนสถานะ กรอง',async()=>{const x=_qtList.find(a=>a.customer_name.includes('<i>')); await changeQuotationStatus(x.id,'paid'); await w(500); _qtStatus='paid'; renderQuotations(); const t=txt('#quotation-list'); _qtStatus=''; renderQuotations(); return t.includes('<i>')&&!t.includes('คุณธนา')});
await step('ใบเสนอราคา: PDF จากเซิร์ฟเวอร์',async()=>{saved.length=0; await downloadQtPdf(_qtList[0].id); return saved[0]===_qtList[0].quotation_no+'.pdf'||saved});
await step('ใบเสนอราคา: ออกเอกสารมีโลโก้',async()=>{const x=_qtList.find(a=>a.customer_name.includes('<i>')); openQuotationModal(x.id); openQtDoc(true); await w(800); const t=txt('#docSale .paper'); return t.includes(x.quotation_no)&&t.includes('ติดตั้ง')&&t.includes('2,675.00')&&t.includes('<i>x</i>')||t});
await step('ใบเสนอราคา: เปลี่ยนเป็นใบแจ้งหนี้',async()=>{docReset(docSale); const e=docSale.elements; e.type.value='invoice'; docType(docSale); return e.no.value.startsWith('IV-')&&txt('#docSale .paper').includes('ใบแจ้งหนี้')});
await step('ใบเสนอราคา: ลบ',async()=>{switchQtTab('list'); await w(500); openQuotationModal(_qtList.find(a=>a.customer_name.includes('<i>')).id); await deleteQuotation(); await w(600); return _qtList.length===n0||[_qtList.length,n0]});
// customers
showView('crm'); await w(800); const c0=_crmCustomers.length;
await step('ลูกค้า: เพิ่ม',async()=>{openCrmCustomerModal(); crmCustForm.elements.name.value='ทดสอบ <b>ชื่อ</b>'; crmCustForm.requestSubmit(); await w(800); return _crmCustomers.length===c0+1 && txt('#crm-customers-list').includes('<b>ชื่อ</b>')});
const cid=()=>_crmCustomers.find(c=>c.name.startsWith('ทดสอบ')).id;
await step('งานขาย: เพิ่ม',async()=>{crmShowTab('deals'); openCrmDealModal(); const e=crmDealForm.elements; e.title.value='งานทดสอบ'; e.customer_id.value=cid(); e.stage.value='won'; e.value.value=5000; e.expected_close.value='2026-12-31'; crmDealForm.requestSubmit(); await w(800); const t=txt('#crm-deals-list'); return t.includes('งานทดสอบ')&&t.includes('5,000.00')&&t.includes('ขายได้')&&t.includes('31 ธ.ค. 69')||t});
await step('งานขาย: แก้ไข',async()=>{openCrmDealModal(_crmDeals.find(d=>d.title==='งานทดสอบ').id); const ok=crmDealForm.elements.customer_id.value==cid(); crmDealForm.elements.stage.value='lost'; crmDealForm.requestSubmit(); await w(800); await loadCrmDeals('lost'); const t=txt('#crm-deals-list'); return ok&&t.includes('งานทดสอบ')});
await step('ลูกค้า: รายละเอียดมีงานขาย',async()=>{await openCrmCustomerDetail(cid()); const m=[...document.querySelectorAll('.ui-modal:not(.hidden)')].pop(); const t=m.innerText; m.querySelector('[data-close]').click(); return t.includes('งานทดสอบ')});
await step('งานขาย: ลบ',async()=>{openCrmDealModal(_crmDeals.find(d=>d.title==='งานทดสอบ').id); await deleteCrmDeal(); await w(500); return !_crmDeals.some(d=>d.title==='งานทดสอบ')});
await step('ลูกค้า: ค้นหาแล้วลบ',async()=>{crmShowTab('customers'); inp($('crm-search'),'ทดสอบ'); await w(600); const n=_crmCustomers.length; await openCrmCustomerDetail(cid()); [...document.querySelectorAll('.ui-modal:not(.hidden) .danger')].pop().click(); await w(700); inp($('crm-search'),''); await w(600); return n===1 && _crmCustomers.length===c0});
// withholding tax, reconciliation
showView('wht'); await w(700);
await step('หัก ณ ที่จ่าย: เดือนปัจจุบัน',async()=>$('wht-ym').value===localDateStr().slice(0,7));
showView('reconciliation'); await w(400);
await step('กระทบยอด: เตือนไฟล์ขาด',async()=>{startReconBtn.click(); await w(300); return document.body.innerText.includes('เลือกไฟล์ยอดขาย')});
await step('กระทบยอด: ไฟล์จริง',async()=>{const set=(n,t)=>{const d=new DataTransfer(); d.items.add(new File([t],n+'.csv',{type:'text/csv'})); reconForm.elements[n].files=d.files; reconPicked(reconForm.elements[n])}; set('marketplace','หมายเลขคำสั่งซื้อ,สถานะการสั่งซื้อ\nA1,สำเร็จแล้ว\n'); set('shipnity','Order ID,ยอดรวม\nA1,100\n'); set('peak','เลขที่เอกสาร,มูลค่า\nIV-1,100\n'); startReconBtn.click(); await w(4000); return !reconSummary.classList.contains('hidden') && txt('#reconTabs').includes('ทั้งหมด')||document.body.innerText.slice(-200)});
await step('กระทบยอด: ล้าง',async()=>{resetReconciliation(); return reconSummary.classList.contains('hidden')&&txt('#reconForm').includes('ไฟล์จาก PEAK')});
// leave the PDF picture on screen for the screenshot
inp(docReplacement.elements.cust_addr,'99/123 อาคารธนาคารกรุงเทพสำนักงานใหญ่ชั้นยี่สิบห้าถนนสุขุมวิทแขวงคลองเตยเหนือเขตวัฒนากรุงเทพมหานคร 10110'); inp(docReplacement.querySelector('[data-k=name]'),'ปูนซีเมนต์และอุปกรณ์ซ่อมแซมห้องประชุมชั้นสองรวมค่าขนส่งและค่าแรงช่างติดตั้งทั้งหมดตามใบสั่งงานเดือนพฤศจิกายน');
const x=document.createElement('div'); x.style='position:fixed;inset:0;z-index:9999;background:#888;overflow:hidden'; x.append(await html2pdf().set({html2canvas:{scale:1}}).from(q('#docReplacement .paper')).toCanvas().get('canvas')); document.body.append(x);
return out.join('\n');
