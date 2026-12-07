const out=[]; const w=ms=>new Promise(r=>setTimeout(r,ms)); const ok=(n,c)=>out.push((c?'PASS ':'FAIL ')+n);
const q=s=>document.querySelector(s); const txt=s=>q(s)?.innerText||'';
const step=async(n,f)=>{try{ok(n,await f())}catch(e){out.push('FAIL '+n+' :: '+e.message)}};
// feed
showView('feed'); await w(1200);
await step('โพสต์พร้อมโพล',async()=>{postInput.value='ทดสอบ <b>โพสต์</b> '+Date.now(); togglePollComposer(); pollQuestion.value='กินอะไรดี'; document.querySelectorAll('.poll-option-input').forEach((i,k)=>i.value='ตัวเลือก '+k); submitPostBtn.click(); await w(1500); return txt('#feedPosts article').includes('<b>โพสต์</b>') && txt('#feedPosts article').includes('กินอะไรดี')});
await step('โหวต',async()=>{q('#feedPosts .fd-poll button').click(); await w(1200); return txt('#feedPosts .fd-poll').includes('1 คน')});
await step('ถูกใจ',async()=>{q('#feedPosts .reaction-trigger').click(); await w(800); return q('#feedPosts .reaction-trigger').classList.contains('on')});
await step('ดูคนกดถูกใจ ปิดด้วย Esc',async()=>{q('#feedPosts [id^=reaction-counts]').click(); await w(700); const open=!!q('.ui-modal .ui-row'); document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); await w(100); return open && !q('.ui-modal:not(.hidden)')});
await step('ความเห็น',async()=>{const a=q('#feedPosts article'),id=a.dataset.postId; toggleComments(id); await w(600); $('comment-input-'+id).value='เห็นด้วย'; submitComment(Number(id)); await w(800); return txt('#comment-list-'+id).includes('เห็นด้วย')});
await step('แก้โพสต์',async()=>{const id=Number(q('#feedPosts article').dataset.postId); editPost(id); editPostInput.value='แก้แล้ว'; saveEditPostBtn.click(); await w(1200); return txt('#feedPosts').includes('แก้แล้ว') && editPostModal.classList.contains('hidden')});
// calendar
showView('calendar'); await w(900);
await step('เพิ่มกิจกรรม เลือกคนเห็น',async()=>{openAddModal(); scheduleTitleInput.value='ประชุมทดสอบ'; $('scheduleVisibility').value='some'; setScheduleVisibility('some'); await w(800); const c=q('#scheduleVisibilitySection input[name=users]'); c.click(); saveScheduleBtn.click(); await w(1200); const s=state.calendar.schedules.find(x=>x.title==='ประชุมทดสอบ'); window._s=s; return s && s.target_users===c.value && txt('#calendarGrid').includes('ประชุมทดสอบ')||('got '+JSON.stringify(s)&&false)});
await step('แก้กิจกรรม จำคนเห็น',async()=>{editSchedule(_s.id); await w(800); const n=document.querySelectorAll('#scheduleVisibilitySection input:checked').length; q('#scheduleModal [data-close]').click(); return n===1 && scheduleModal.classList.contains('hidden')});
await step('วันในปฏิทิน',async()=>{q('.cal .ev[data-id="'+_s.id+'"]').click(); await w(300); const t=txt('#dayDetailList'); return t.includes('ประชุมทดสอบ')});
await step('เสร็จแล้ว+ลบ',async()=>{await toggleScheduleStatus(_s.id); await w(700); const d=q('#dayDetailList .done'); await deleteSchedule(_s.id); await w(700); closeDayDetailModalAction(); return !!d && !state.calendar.schedules.some(x=>x.id===_s.id)});
await step('เพิ่มงาน',async()=>{todoInput.value='งานทดสอบ'; addTodoTask(); await w(1000); return txt('#todoList').includes('งานทดสอบ')});
// leave
showView('leave'); await w(1200);
await step('ขอลา',async()=>{const d=localDateStr(new Date(Date.now()+10*864e5)); leaveStartDate.value=d; leaveStartDate.dispatchEvent(new Event('input')); const auto=leaveEndDate.value===d; leaveType.value='Vacation'; leaveReason.value='ทดสอบ'; leaveRequestForm.requestSubmit(); await w(1500); return auto && txt('#leaveHistoryList').includes('ลาพักร้อน')&&txt('#leaveHistoryList').includes('รออนุมัติ')});
await step('ข้อความเรื่องลา',async()=>{q('#leaveHistoryList .ui-icon').click(); await w(500); leaveCommentInput.value='ขอบคุณ <i>x</i>'; leaveCommentForm.requestSubmit(); await w(900); const t=txt('#leaveCommentList'); leaveCommentModal.classList.add('hidden'); return t.includes('<i>x</i>')});
// attendance
showView('attendance'); await w(900);
await step('ลงเวลา',async()=>{const b=txt('#attClockBtn'); $('attClockBtn').click(); await w(1800); return b!==txt('#attClockBtn') && txt('#attCheckInTime')!=='-'});
// notifications
showView('notifications'); await w(900);
await step('อ่านทั้งหมด',async()=>{await readAllNotifications(); await w(300); return $('notifReadAllBtn').classList.contains('hidden')});
// home
showView('home'); await w(1800);
await step('หน้าหลักแสดงเวลาเข้างาน',async()=>txt('#homeAttStatusTitle').includes('เข้า'));
await step('หน้าหลักมีกำหนดการ',async()=>q('#dashWeek .ev')!==null||txt('#dashWeek'));
await step('สุ่มร้าน',async()=>{await rollLunch(); return txt('#dashLunchPlaceName').length>0});
await step('พยากรณ์อากาศ',async()=>{showWeatherDetail(); const n=$('dailyForecastList').children.length; q('#weatherDetailModal [data-close]').click(); return n===7});
// team messages
openMobileChat(); await w(1000);
await step('สร้างกลุ่ม',async()=>{await openStartDm(); openCreateGroup(); await w(600); newGroupName.value='กลุ่มทดสอบ'; memberSelectList.querySelector('input').click(); await handleCreateGroup(); await w(1200); return txt('#chatHeaderName')==='กลุ่มทดสอบ' && !groupChatModal.classList.contains('hidden')});
await step('ส่งข้อความ',async()=>{groupChatInput.value='สวัสดี <b>x</b>'; await sendUnifiedMessage(); await w(900); return txt('#groupChatMessages').includes('<b>x</b>')});
await step('ตอบ',async()=>{q('.tm-msg .acts button').click(); const r=!replyPreview.classList.contains('hidden'); groupChatInput.value='ตอบกลับ'; await sendUnifiedMessage(); await w(900); return r && !!q('.tm-msg .quote')});
await step('แก้ข้อความ',async()=>{const m=state.groupChat.messages.at(-1); editChatMessage('room',m.id,$('msg-row-'+m.id)); q('.tm-msg .edit textarea').value='แก้ไขแล้วนะ'; q('.tm-msg .edit').requestSubmit(); await w(900); return txt('#groupChatMessages').includes('แก้ไขแล้วนะ')});
await step('สมาชิก',async()=>{await openRoomMembersPanel(); await w(300); const n=document.querySelectorAll('.ui-modal .ui-row').length; q('.ui-modal:not(.hidden) [data-close]').click(); return n>=1});
await step('แชทส่วนตัว',async()=>{startPrivateChat('nok','นก'); await w(900); return txt('#chatHeaderName')==='นก' && !voiceCallBtn.classList.contains('hidden')});
await step('ไปหน้าอื่นแล้วปิดเอง',async()=>{showView('home'); await w(200); return groupChatModal.classList.contains('hidden') && q('#nav-home').classList.contains('active')});
// AI
showView('chat'); await w(500);
await step('เลือกบทบาท AI',async()=>{const b=document.querySelectorAll('#personaList button')[1]; b.click(); return txt('#activePersonaName').length>0});
return out.join('\n');
