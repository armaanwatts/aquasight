// Real UI recording only. No intercepted APIs, injected app state, fake weather, or model claims.
// npm install --prefix scripts; run local app, then: node scripts/record_demo.js
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {launch,base}=require('./browser_helpers.cjs');
const root=path.resolve(__dirname,'..');
const out=path.join(root,'docs/evidence/video');fs.mkdirSync(out,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const jury=process.argv.includes('--jury');
(async()=>{
 const voice=['wav','mp3','m4a'].map(ext=>path.join(root,'assets',(jury?'jury_voiceover.':'voiceover.')+ext)).find(p=>fs.existsSync(p));
 const probe=p=>JSON.parse(execFileSync('ffprobe',['-v','error','-show_format','-show_streams','-of','json',p],{encoding:'utf8'}));
 const voiceDuration=voice?Number(probe(voice).format.duration):null;
 // Team narration sets overall dwell length. Never synthesize a voice without explicit credentials/choice.
 let target=voiceDuration?Math.min(jury?89:59,Math.max(jury?78:48,voiceDuration)):(jury?86:53);
 const tempo=voiceDuration?voiceDuration/target:1;
 if(voice&&Math.abs(tempo-1)>.08)throw new Error('Human recording cannot fit the selected duration with <=8% stretch. Supply a matching recording.');
 const browser=await launch();
 const warm=await browser.newContext();
 const preflight=await warm.newPage();
 const live=[];
 for(const name of ['Powai','Bandra','Thane']){
  const r=await (await preflight.request.get(base+'/api/v1/public/neighborhoods/'+encodeURIComponent(name))).json();
  live.push({place:name,status:r.weather?.status, fetched_at:r.weather?.fetched_at});
 }
 await warm.close();
 const context=await browser.newContext({viewport:{width:1920,height:1080},recordVideo:{dir:out,size:{width:1920,height:1080}}});
 await context.addInitScript(()=>{
  addEventListener('DOMContentLoaded',()=>{
   const style=document.createElement('style');style.textContent=`#demo-caption{position:fixed;bottom:18px;left:4%;width:92%;box-sizing:border-box;padding:18px 26px;border-radius:12px;background:#102a43f5;color:white;font:600 24px/1.4 system-ui;z-index:2147483647;box-shadow:0 6px 28px #0003;pointer-events:none}#demo-dot{position:fixed;width:15px;height:15px;top:20px;left:20px;border:3px solid #fff;background:#3272a1;border-radius:50%;box-shadow:0 0 0 2px #143950;z-index:2147483647;pointer-events:none;transform:translate(-50%,-50%)}body{padding-bottom:120px!important}`;
   document.head.appendChild(style);
   const cap=document.createElement('div');cap.id='demo-caption';cap.textContent='AquaSight · Team Yorkers · PCCOE International Grand Challenge 2026';document.body.appendChild(cap);
   const dot=document.createElement('div');dot.id='demo-dot';document.body.appendChild(dot);
   addEventListener('mousemove',e=>{dot.style.left=e.clientX+'px';dot.style.top=e.clientY+'px'});
  });
 });
 const page=await context.newPage();page.setDefaultTimeout(8000);
 page.on('dialog',d=>d.accept());
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const caption=text=>page.locator('#demo-caption').evaluate((el,t)=>el.textContent=t,text);
 const start=Date.now();
 const juryTimes={3:10,6:18,9:22,12:26,14:29,16:32,20:37,23:43,27:48,32:52,35:58,37:62,39:66,42:71,44:74,47:75,53:86};
 const at=async seconds=>{const remaining=start+seconds*(target/(jury?86:53))*1000-Date.now();if(remaining>0)await sleep(remaining)};
 const until=seconds=>at(jury?juryTimes[seconds]:seconds);
 const explanation=async(kind)=>page.evaluate(kind=>{
  document.getElementById('jury-explanation')?.remove();
  const box=document.createElement('div');box.id='jury-explanation';
  box.style.cssText='position:fixed;inset:0;z-index:2147483646;background:linear-gradient(120deg,#102a43,#164c65);color:white;display:flex;align-items:center;justify-content:center;padding:100px;font-family:system-ui;box-sizing:border-box';
  const cards=kind==='intro'?[
   ['Citizen information','Understand rainfall context, its source and its time.'],
   ['Historical research','Explore Mumbai monsoon patterns and research evidence.'],
   ['Response simulation','Follow a fictional report through a coordinated workflow.']
  ]:[
   ['FastAPI + JavaScript','A lightweight backend and responsive HTML/CSS interface.'],
   ['Separate data paths','Model weather, historical research and fictional operations stay distinct.'],
   ['SQLite sandbox','Signed demo sessions, role checks, CSRF protection and an audit trail.']
  ];
  box.innerHTML='<div style="max-width:1600px;width:100%"><div style="font-size:22px;letter-spacing:3px;color:#a8d6ea;margin-bottom:24px">Team Yorkers · PCCOE International Grand Challenge 2026</div><h1 style="font-size:68px;line-height:1.15;margin:0 0 18px">'+(kind==='intro'?'AquaSight':'Transparent information.<br>Traceable actions.')+'</h1><p style="font-size:29px;line-height:1.5;color:#daedf5;margin-bottom:42px">'+(kind==='intro'?'Clear flood information. Coordinated response. Built for Mumbai.':'A working demonstration with explicit sources and data boundaries.')+'</p><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px">'+cards.map(c=>'<div style="padding:26px;border:1px solid #ffffff36;border-radius:16px;background:#ffffff0c"><h2 style="font-size:26px;margin:0 0 18px">'+c[0]+'</h2><p style="font-size:23px;line-height:1.5;margin:0;color:#daedf5">'+c[1]+'</p></div>').join('')+'</div></div>';
  document.body.appendChild(box);
 },kind);
 const click=async selector=>{const el=page.locator(selector).first();await el.scrollIntoViewIfNeeded();const b=await el.boundingBox();if(b)await page.mouse.move(b.x+b.width/2,b.y+b.height/2,{steps:12});await el.click()};
 const choose=async name=>{await page.selectOption('#place-switch',name);await page.waitForFunction(n=>state.publicInfo?.location===n,name);await page.locator('.rainfall-card').evaluate(el=>window.scrollTo(0,el.offsetTop-110))};
 await page.goto(base+'/citizen');await page.waitForFunction(()=>state.publicInfo!==null&&state.csrf!==null&&state.assessment!==null&&state.wards!==null);
 await caption(jury?'AquaSight connects three needs: understandable rainfall information, historical research and a coordinated response simulation.':'Meet AquaSight · Team Yorkers · PCCOE International Grand Challenge 2026');
 if(jury){await explanation('intro');await at(6);await page.locator('#jury-explanation').evaluate(el=>el.remove())}
 await page.mouse.move(1070,390,{steps:12});
 // Native selects are platform surfaces and may not be present in recordVideo. Expand the
 // actual grouped <select> temporarily so its real options are legible in the recording.
 await page.locator('#place-switch').evaluate(el=>{el.size=12;el.style.height='310px'});await until(3);
 await page.locator('#place-switch').evaluate(el=>{el.size=0;el.style.height=''});
 await choose('Powai');await caption(jury?'Citizen Home: choose a neighborhood and compare past rainfall estimates with upcoming weather forecasts, each with source and time.':'Powai · Up-to-date rainfall with source, kind and valid time');await until(6);
 await choose('Bandra');await caption('Bandra · Model-based weather data (Open-Meteo). Not an official IMD observation.');await until(9);
 await choose('Thane');await caption(jury?'Ten Mumbai and MMR locations. Grid coordinates, valid intervals and retrieval age explain exactly what each value represents.':'Thane · Point model rainfall, with retrieval time and age');await until(12);
 await page.selectOption('#language','hi');await caption(jury?'Accessible citizen information in English, हिन्दी and मराठी.':'English · हिन्दी · मराठी');await until(14);
 await page.selectOption('#language','mr');await until(16);
 await page.selectOption('#language','en');await page.locator('.official-links').scrollIntoViewIfNeeded();await caption(jury?'For official warnings, follow IMD (India Meteorological Department), BMC (Brihanmumbai Municipal Corporation) and NDMA.':'Quick links to IMD (India Meteorological Department), BMC (Brihanmumbai Municipal Corporation) and NDMA');await until(20);
 await page.goto(base+'/research');await page.waitForSelector('#historical-date');
 await caption(jury?'Historical Flood AI: choose a past monsoon date to explore Mumbai-wide research. This is separate from current weather.':'Historical Flood AI · Explore past monsoon days');
 await page.fill('#historical-date','2022-07-16');await page.locator('#historical-date').dispatchEvent('change');await until(23);
 await page.waitForFunction(()=>state.assessment?.date==='2022-07-16');await page.locator('.rain-chart').evaluate(el=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-150));await caption(jury?'Rainfall charts connect archived rainfall with recorded event-start days. Historical results are not current neighborhood forecasts.':'Historical rainfall charts · Mumbai-wide research');await until(27);
 await page.locator('.map-panel').evaluate(el=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-120));await caption(jury?'The Mumbai ward map adds geographic context; its boundaries do not indicate neighborhood flood probabilities.':'Mumbai ward map · Administrative boundaries');await until(32);
 await page.goto(base+'/demo');await page.waitForFunction(()=>state.csrf!==null&&state.assessment!==null&&state.analytics!==null&&state.wards!==null);
 await caption(jury?'Response simulation: a citizen submits a fictional waterlogging report in an isolated sandbox.':'Try the fictional response simulation · Every step is tracked');
 await click('[data-action="scenario-step"][data-step="1"]');await click('[data-action="scenario-open"]');await page.waitForFunction(()=>state.role==='citizen');
 await page.fill('#report-title','Fictional waterlogging demonstration');
 await page.fill('#report-description','A fictional junction with waterlogging for the AquaSight simulation. No real emergency.');
 await click('[data-action="submit-report"]');await page.waitForFunction(()=>state.scenarioStep===2);await until(35);
 await click('[data-action="scenario-open"]');await page.waitForFunction(()=>state.role==='verification'&&state.route==='/command');
 await click('[data-action="verify"]');await page.waitForSelector('[data-action="draft-warning"]');
 await caption(jury?'A verification officer reviews the report before it can move to assignment.':'An officer verifies the fictional report');await until(37);
 await page.selectOption('#role-switch','dispatcher');await page.waitForFunction(()=>state.role==='dispatcher');
 await click('[data-action="dispatch"]');await page.waitForFunction(()=>state.incidents.find(i=>i.id===state.selectedIncident)?.status==='assigned');
 await caption(jury?'A dispatcher assigns a demonstration team. Server-side role checks control who can perform each action.':'A dispatcher assigns a demonstration team');await until(39);
 await page.selectOption('#role-switch','field');await page.waitForFunction(()=>state.role==='field');
 for(const status of ['en_route','on_site','resolved']){
  await click(`[data-action="field-progress"][data-status="${status}"]`);
  await page.waitForFunction(s=>state.incidents.find(i=>i.id===state.selectedIncident)?.status===s,status);
  await sleep(250);
 }
 await caption(jury?'The field team records En Route, On Site and Resolved, completing the simulated response cycle.':'The field team updates the case through to Resolved');await until(42);
 await page.locator('.audit-trail').scrollIntoViewIfNeeded();
 await caption(jury?'Every transition is preserved in an audit trail. The fictional scenario can be reset for the next demonstration.':'Audit trail · A persistent record of the simulated workflow');const workflow=await page.evaluate(()=>({incident:state.incidents.find(i=>i.id===state.selectedIncident),history:state.history.filter(h=>h.incident_id===state.selectedIncident)}));await until(44);
 await click('[data-action="reset"]');await page.waitForFunction(()=>state.analytics?.total===3);await until(47);
 if(jury){await explanation('technical');await caption('Built with FastAPI, JavaScript/HTML/CSS and SQLite. Transparent sources, separated data and an auditable workflow.');await at(81);await page.locator('#jury-explanation').evaluate(el=>el.remove())}
 await page.evaluate(()=>{
  const close=document.createElement('div');close.id='demo-closing';close.style.cssText='position:fixed;inset:0;z-index:2147483646;background:#102a43;color:white;display:flex;align-items:center;justify-content:center;text-align:center;font-family:system-ui';
  close.innerHTML='<div><div style="font-size:80px;font-weight:750;margin-bottom:30px">AquaSight</div><div style="font-size:42px;line-height:1.5">Clear flood information.<br>Coordinated response.<br>Built for Mumbai.</div><div style="font-size:23px;margin-top:40px">Team Yorkers · PCCOE International Grand Challenge 2026</div></div>';document.body.appendChild(close);
 });
 await caption('AquaSight · Clear flood information. Coordinated response. Built for Mumbai.');await sleep(5000*(target/(jury?86:53)));await until(53);
 const video=page.video();await context.close();const raw=await video.path();await browser.close();
 if(errors.length)throw new Error(errors.join('\n'));
 const rawDuration=Number(probe(raw).format.duration);
 const finalDuration=Math.min(jury?89:59,target);
 const file=path.join(out,jury?'AquaSight-jury-presentation.mp4':'AquaSight-demo.mp4');
 const args=['-y','-i',raw];
 if(voice)args.push('-i',voice);else args.push('-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000');
 args.push('-filter_complex',`[0:v]setpts=${finalDuration/rawDuration}*PTS,fps=30,scale=1920:1080,setsar=1[v];[1:a]${voice?`loudnorm=I=-16:TP=-1.5:LRA=11,atempo=${tempo}`:'anull'}[a]`,
  '-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',String(finalDuration),'-movflags','+faststart',file);
 execFileSync('ffmpeg',args,{stdio:'ignore'});
 fs.writeFileSync(path.join(out,jury?'jury-recording.json':'recording.json'),JSON.stringify({recorded_at:new Date().toISOString(),audience:jury?'jury':'demo',voice:voice?'human recording':'silent; pending human recording',live_preflight:live,workflow,raw_duration:rawDuration,final:probe(file),page_errors:errors},null,2));
 console.log(file+'\nVoice: '+(voice?'human':'silent, pending a human recording'));
})().catch(e=>{console.error(e);process.exit(1)});
