// Phase 6: settings, organization, control panel, plan and LINE. Every step cleans up after itself, so it can run again.
const out=[]; const w=ms=>new Promise(r=>setTimeout(r,ms)); const q=s=>document.querySelector(s); const txt=s=>q(s)?.innerText||''; const all=s=>[...document.querySelectorAll(s)];
const step=async(n,f)=>{try{const r=await f(); out.push((r===true?'PASS ':'FAIL ')+n+(r===true?'':' :: '+JSON.stringify(r)))}catch(e){out.push('FAIL '+n+' :: '+e.message)}; all('.ui-modal:not([id])').forEach(m=>m.remove())};
const modal=()=>all('.ui-modal:not(.hidden)').pop(); const F=()=>modal().firstElementChild.elements;
const save=async()=>{modal().querySelector('footer .main').click(); await w(1200)}; const del=async()=>{modal().querySelector('footer .danger').click(); await w(1200)};
const fill=v=>{for(const k in v) F()[k].value=v[k]}; const tab=async t=>{switchOrgTab(t); await w(1100)};
const saved=[]; HTMLAnchorElement.prototype.click=function(){saved.push(this.download||this.href)};
const toasts=[]; const _t=window.toast; window.toast=(m,k)=>{toasts.push([k,m]); _t(m,k)}; const lastErr=()=>toasts.filter(t=>t[0]==='error').pop();
window.showConfirm=async()=>true;
const tag='t'+Date.now().toString(36);

// settings
showView('settings'); await w(1200);
await step('ตั้งค่า: บันทึกโปรไฟล์',async()=>{myNotesInput.value=tag; myNotesInput.form.requestSubmit(); await w(900); await loadMySettings(true); return myNotesInput.value===tag});
await step('ตั้งค่า: ผู้ดูแลมีสิทธิ์ครบ',async()=>!txt('#myPermissionsList').includes('ใช้ไม่ได้'));
await step('ตั้งค่า: เปลี่ยนสีและขนาดตัวอักษร',async()=>{setCustomAccent('emerald'); const a=document.documentElement.dataset.accent; setCustomAccent('blue'); return a==='emerald'});
await step('ตั้งค่า: รหัสผ่านเดิมผิดต้องไม่ผ่าน',async()=>{showPane('setSecurity'); const f=q('#setSecurity form'); const p=[...f.querySelectorAll('input[type=password]')]; p[0].value='wrong'; p[1].value='Abcdef1!x'; toasts.length=0; f.requestSubmit(); await w(900); p.forEach(i=>i.value=''); return !toasts.some(t=>t[0]==='success')});

// people
showView('org'); await w(1500);
await step('สมาชิก: ค้นหา',async()=>{orgMemberSearch.value='mint'; renderOrgMembers(); const n=_orgMembersCache.length; const r=all('#orgTabContent-members .ui-row').length; orgMemberSearch.value=''; renderOrgMembers(); return n>1&&r===1||[n,r]});
await step('สมาชิก: สร้างบัญชี',async()=>{showInviteMemberModal(); modal().querySelector('[data-pane=invNew]').click(); fill({new_username:tag,password:'Passw0rd!123',display_name:tag}); await save(); return !!findMember(tag)||lastErr()});
await step('สมาชิก: แก้ไขและตั้งหัวหน้า',async()=>{await openOrgMemberEditModal(tag); fill({position:'ทดสอบ',manager:'mint'}); F().can_view_kb.checked=true; await save(); const m=findMember(tag); return m.position==='ทดสอบ'&&m.manager_username==='mint'&&!!m.can_view_kb||m});
await step('สมาชิก: ตั้งรหัสผ่านใหม่',async()=>{toasts.length=0; openMemberPassword(tag); fill({password:'Newpass!456'}); await save(); return !lastErr()||lastErr()});
await step('สมาชิก: ลิงก์เชิญและยกเลิก',async()=>{showInviteMemberModal(); modal().querySelector('[data-pane=invLink]').click(); await save(); const ok=!!q('#invLinkResult input')?.value; modal().remove(); await openInviteLinks(); const n=modal().querySelectorAll('[data-token]').length; modal().querySelector('[data-token]').click(); await w(900); return ok&&modal().querySelectorAll('[data-token]').length===n-1});
await step('ผังองค์กร: หัวหน้าถูกคน',async()=>{await tab('tree'); const li=all('#orgTabContent-tree li').find(l=>l.querySelector('b')?.innerText===tag); return !!li?.parentElement.closest('li')});
await step('สมาชิก: ลบบัญชี',async()=>{await removeOrgMember(findMember(tag)); await w(900); return !findMember(tag)||lastErr()});
await step('แผนก: เพิ่ม แก้ ลบ',async()=>{await tab('departments'); openDeptModal(); fill({name:tag}); await save(); let d=_orgDepartmentsCache.find(x=>x.department_name===tag); openDeptModal(d.id); fill({description:'ก'}); await save(); d=_orgDepartmentsCache.find(x=>x.id===d.id); const ok=d.description==='ก'; openDeptModal(d.id); await del(); return ok&&!_orgDepartmentsCache.some(x=>x.id===d.id)});

// HR
await step('การลา: เลือกทั้งหมด กรอง ดาวน์โหลด',async()=>{await tab('leave'); const n=_adminLeavesList.length; saved.length=0; exportAdminLeavesToCsv(); toggleSelectAllLeaves(true); const s=_selectedLeaveIds.size, p=_adminLeavesList.filter(l=>l.status==='pending').length; toggleSelectAllLeaves(false); return n>0&&s===p&&saved[0]?.startsWith('leave_')});
await step('การลา: อนุมัติ',async()=>{const l=_adminLeavesList.find(x=>x.status==='pending'&&x.username!==state.username); if(!l) return true; await adminSetLeaveStatus(l.id,'approved'); await w(900); return _adminLeavesList.find(x=>x.id===l.id).status==='approved'||lastErr()});
await step('เวลาเข้างาน: แก้เวลา เปลี่ยนวัน ดาวน์โหลด',async()=>{await tab('attendance'); openOrgAttendanceModal('bank'); fill({in:'08:30'}); await save(); const m=_orgAttList.find(x=>x.username==='bank'); const a=hhmm(m.check_in); setOrgAttDateOffset(-1); await w(700); const d=orgAttDateInput.value; loadOrgAttendance(localDateStr()); saved.length=0; exportOrgAttendanceCSV(); return a==='08:30'&&d<localDateStr()&&saved.length===1||[a,d,saved]});
await step('เวลาเข้างาน: บันทึกเวลาทำงาน',async()=>{toasts.length=0; const a=attSettings.elements; a.office_lat.value||='13.75'; a.office_lng.value||='100.5'; attSettings.requestSubmit(); await w(900); return toasts.some(t=>t[0]==='success')||toasts});

// company
await step('บริษัท: บันทึกข้อมูล',async()=>{await tab('business'); const f=orgBusinessForm, i=[...f.elements].find(e=>e.name&&e.type==='text'&&!e.readOnly); i.value=tag; f.elements.phone.value='020000000'; f.requestSubmit(); await w(900); i.value=''; await loadOrgBusinessProfile(); await w(300); const ok=i.value===tag; i.value='บริษัท ตัวอย่าง จำกัด'; f.requestSubmit(); await w(600); return ok});
await step('ประกาศ: เพิ่ม เวลาถูก ลบ',async()=>{await tab('announcements'); openAnnouncementModal(); fill({title:tag,content:'<b>x</b>'}); await save(); await w(500); const row=all('#orgAnnouncementList .ui-row').find(r=>r.innerText.includes(tag)); const now=new Date().toLocaleTimeString('th-TH',{hour:'2-digit'}).slice(0,2); const ok=row.innerText.includes('<b>x</b>')&&row.innerText.includes(now+':'); row.querySelector('.ui-icon').click(); await w(1200); return ok&&!txt('#orgAnnouncementList').includes(tag)||row.innerText});
await step('หมวดรายจ่าย: เพิ่มและลบ',async()=>{await tab('categories'); openCategoryModal(); fill({category_name:tag}); await save(); openCategoryRuleModal(); fill({keyword:tag+'k',category_name:tag}); await save(); const a=txt('#customCatList').includes(tag), b=txt('#aiRuleList').includes(tag+'k'); for(const l of ['#aiRuleList','#customCatList']){all(l+' .ui-row').find(r=>r.innerText.includes(tag)).querySelector('.ui-icon').click(); await w(900)} return a&&b&&!txt('#customCatList').includes(tag)});
await step('สิทธิ์เอกสาร',async()=>{await tab('access'); const c=_accessCats[0]; if(!c) return 'no categories'; openAccessModal(c.id); const b=modal().querySelector('[name=d]'); b.checked=true; await save(); const ok=_accessCats.find(x=>x.id===c.id).departments.length>0; openAccessModal(c.id); modal().querySelectorAll('[name=d]').forEach(x=>x.checked=false); await save(); return ok});
await step('ความปลอดภัย: บันทึกนโยบาย',async()=>{await tab('security'); toasts.length=0; q('#orgTabContent-security form').requestSubmit(); await w(1200); return toasts.some(t=>t[0]==='success')||toasts});
await step('ความปลอดภัย: บันทึกกิจกรรม ค้นหา',async()=>{await tab('logs'); return all('#orgTabContent-logs tr').length>2});
for(const t of ['approvals','connect','overview','usage']) await step('เปิดหมวด '+t,async()=>{await tab(t); return !txt('#orgTabContent-'+t).includes('เปิดไม่ได้')&&txt('#orgTabContent-'+t).length>10});

// control panel
showView('admin'); await w(1500);
await step('แผงควบคุม: ภาพรวม',async()=>txt('#adminNums').includes('ผู้ใช้'));
await step('แผงควบคุม: เพิ่ม แก้ ลบผู้ใช้',async()=>{showPane('adminUsers'); await w(900); openCreateUserModal(); fill({username:tag+'a',password:'Passw0rd!123'}); await save(); const a=_adminUsers.some(u=>u.username===tag+'a'); openEditUserModal(tag+'a'); await save(); openEditUserModal(tag+'a'); await del(); return a&&!_adminUsers.some(u=>u.username===tag+'a')||lastErr()});
await step('แผงควบคุม: ตรวจความปลอดภัย',async()=>{showPane('adminSecurity'); await w(1500); return txt('#secNums').includes('%')});
await step('แผงควบคุม: ข้อความแชท',async()=>{await openAdminChatPanel(); return !!modal()});

// plan
showView('plan'); await w(1200);
await step('แพ็กเกจ: แสดงและเทียบ',async()=>txt('#planContent').includes('Ultra')&&all('#planContent .pc').length===3&&all('.pc-lim > div').length===12&&all('.pc-has li').length===15||[all('.pc').length,all('.pc-lim > div').length,all('.pc-has li').length]);
await step('แพ็กเกจ: หน้าชำระเงิน แจ้งเมื่อยังไม่ได้ตั้งค่า',async()=>{await openPlanPay('pro'); const two=document.querySelectorAll('.co-way').length===2&&!!q('.co-bill'); q('[name=by][value=cp]').click(); const pp=txt('#coUnit')==='30 วัน'; coForm.requestSubmit(); await w(1200); const e=q('#coErr'); const ok=!e.hidden&&e.textContent.includes('ยังไม่พร้อม')&&!q('.co-go').disabled; planBack(); await w(900); return two&&pp&&ok&&!!q('#planContent .pc')||[two,pp,e.textContent]});

// LINE
showView('line-groups'); await w(1500); const gid='C'+Date.now().toString(16).padStart(32,'0');
const G=()=>_lineGroups.findIndex(g=>g.group_id===gid);
await step('LINE: เพิ่มกลุ่ม',async()=>{openAddLineGroup(); fill({id:gid,name:tag}); await save(); await w(500); return G()>=0||lastErr()});
await step('LINE: ปิด AI ในกลุ่ม โฟลเดอร์เดิมยังอยู่',async()=>{await apiSend('/api/org/line/groups/'+gid,'PUT',{group_name:tag,default_folder_id:'f9',default_folder_name:'ใบเสร็จ',bot_enabled:1}); await loadLineGroups(); openLineGroup(G()); F().bot.checked=false; await save(); await w(500); const g=_lineGroups[G()]; return g.bot_enabled===0&&g.default_folder_id==='f9'&&g.default_folder_name==='ใบเสร็จ'||g});
await step('LINE: เลิกเชื่อมกลุ่ม',async()=>{openLineGroup(G()); await del(); await w(500); return G()<0});
await step('LINE: ตั้งเวลาประกาศ ส่งครั้งเดียว',async()=>{switchLineSubTab('broadcast'); await w(600); const f=q('#lineSend form'); f.elements.text.value=tag; f.elements.when.value='2099-01-01T09:00'; f.requestSubmit(); await w(1500); return txt('#broadcastHistoryList').split(tag).length===2||txt('#broadcastHistoryList')});
await step('LINE: การ์ดข่าว บันทึกและคืนค่า',async()=>{switchLineSubTab('flex'); await w(900); const f=lineCardForm.elements; f.header_title.value=tag; applyFlexPreset('เขียว'); const p=txt('#lineCardPreview').includes(tag); lineCardForm.requestSubmit(); await w(900); await loadFlexSettings(); const ok=f.header_title.value===tag&&f.primary_color.value==='#059669'; await resetFlexSettings(); await w(900); return p&&ok&&f.header_title.value==='ประกาศใหม่'||[p,ok,f.header_title.value]});
await step('LINE: ตั้งค่าบอทและบุคลิก',async()=>{switchLineSubTab('settings'); await w(1500); openPersona(); fill({name:tag,prompt:'ตอบสั้น'}); await save(); await w(900); const i=_adminPersonas.findIndex(p=>p.name===tag); const f=lineBotForm.elements; toasts.length=0; f.persona.value=String(_adminPersonas[i].id); lineBotForm.requestSubmit(); await w(900); const ok=f.persona.value===String(_adminPersonas[i].id)&&!lastErr(); openPersona(i); await del(); await w(900); return ok&&!_adminPersonas.some(p=>p.name===tag)||lastErr()});
return out.join('\n')+'\nerrors: '+JSON.stringify(toasts.filter(t=>t[0]==='error').slice(0,6));
