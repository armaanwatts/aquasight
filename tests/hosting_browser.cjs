// Real app acceptance. Uses actual reachable weather; no fabricated rainfall.
// AQUASIGHT_DEMO_URL=https://... node tests/hosting_browser.cjs
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,base}=require('../scripts/browser_helpers.cjs');
(async()=>{
 const browser=await launch();
 const results=[];
 try{
  const context=await browser.newContext({viewport:{width:1440,height:1000},ignoreHTTPSErrors:base.includes('127.0.0.1')});
  const page=await context.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base+'/about');
  await page.waitForFunction(()=>state.csrf&&state.assessment);
  assert((await page.locator('main').textContent()).includes('Shipa Gite'));
  assert((await page.locator('main').textContent()).includes('Emergency deployment: NO-GO'));
  await page.screenshot({path:path.resolve(__dirname,'../docs/evidence/hosting-about-desktop.png'),fullPage:true});
  await page.evaluate(()=>navigate('/research'));
  await page.fill('#historical-date','2021-07-15');
  await page.dispatchEvent('#historical-date','change');
  await page.waitForFunction(()=>state.assessment?.date==='2021-07-15'&&state.series?.year===2021);
  assert((await page.locator('.chart-panel h2').textContent()).includes('2021'));
  const lifecycle=await page.evaluate(async()=>{
   await switchRole('citizen');
   const created=await api('/api/v1/demo/incidents',{method:'POST',body:JSON.stringify({location:'Powai',title:'Fictional hosted browser test',description:'Synthetic exercise only, no real citizen data',severity:'Moderate'})});
   await switchRole('verification');
   await api('/api/v1/demo/incidents/'+created.id+'/review',{method:'POST',body:JSON.stringify({approved:true})});
   await switchRole('dispatcher');
   await api('/api/v1/demo/incidents/'+created.id+'/assign',{method:'POST',body:JSON.stringify({team_id:'TEAM-01'})});
   await switchRole('field');
   for(const status of ['en_route','on_site','resolved'])await api('/api/v1/demo/incidents/'+created.id+'/progress',{method:'POST',body:JSON.stringify({status})});
   await refresh();
   const status=state.incidents.find(x=>x.id===created.id).status;
   const history=(await api('/api/v1/demo/history?incident_id='+created.id)).items.length;
   await switchRole('admin');await api('/api/v1/demo/reset',{method:'POST',body:'{}'});await refresh();
   return {status,history,reset_incidents:state.incidents.length,storage:state.storage};
  });
  assert.equal(lifecycle.status,'resolved');assert.equal(lifecycle.history,6);assert.equal(lifecycle.reset_incidents,3);
  await page.evaluate(()=>navigate('/citizen'));
  await page.waitForFunction(()=>state.publicInfo?.weather||state.publicInfoError,{},{timeout:45000});
  const weather=await page.evaluate(()=>({status:state.publicInfo?.weather?.status||'unavailable',reason:state.publicInfo?.weather?.reason||state.publicInfoError}));
  if(weather.status==='current')assert.equal(await page.locator('.rain-total').count(),4);
  else assert.equal(await page.locator('.rain-total').count(),0);
  assert((await page.locator('.rainfall-card').textContent()).includes('Not an official IMD observation.'));
  await context.setOffline(true);await page.evaluate(()=>dispatchEvent(new Event('offline')));
  assert.equal(await page.locator('.rain-total').count(),0);
  assert.deepEqual(errors,[]);
  results.push({viewport:'desktop',about:true,selected_year_chart:true,lifecycle,weather,offline_hides_values:true,page_errors:errors});
  await context.close();
  const mobile=await browser.newContext({viewport:{width:390,height:844},ignoreHTTPSErrors:base.includes('127.0.0.1')});
  const m=await mobile.newPage();await m.goto(base+'/about');
  await m.waitForFunction(()=>state.csrf);
  assert(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await m.screenshot({path:path.resolve(__dirname,'../docs/evidence/hosting-about-mobile.png'),fullPage:true});
  results.push({viewport:'390x844',about:true,no_horizontal_overflow:true});await mobile.close();
  fs.writeFileSync(path.resolve(__dirname,'../docs/evidence/hosting-browser-check.json'),JSON.stringify({checked_at:new Date().toISOString(),base,results},null,2));
  console.log('Hosting browser checks passed: identity, roadmap, selected year, full demo lifecycle, reset, real weather state, offline, mobile.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});
