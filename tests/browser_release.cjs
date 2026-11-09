// Final real-browser acceptance. Only failure injection blocks requests; no fabricated readings.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {launch,base}=require('../scripts/browser_helpers.cjs');
(async()=>{
 const browser=await launch();
 try{
  const results=[];
  for(const viewport of [{width:1440,height:1080},{width:390,height:844}]){
   const context=await browser.newContext({viewport});
   const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base+'/citizen');
   await page.waitForFunction(()=>state.places.length===10&&state.publicInfo?.weather?.status==='current');
   assert.equal(await page.locator('#place-switch optgroup').count(),2);
   await page.selectOption('#place-switch','Thane');
   await page.waitForFunction(()=>state.publicInfo?.location==='Thane');
   assert.equal(await page.locator('.rain-total').count(),4);
   for(const language of ['hi','mr','en']){
    await page.selectOption('#language',language);
    assert.equal(await page.locator('html').getAttribute('lang'),language);
   }
   assert(await page.locator('.rain-source').textContent().then(t=>t.includes('Not an official IMD observation.')));
   // Force the browser offline after successful real data; old values must disappear.
   await context.setOffline(true);
   await page.evaluate(()=>dispatchEvent(new Event('offline')));
   await page.waitForFunction(()=>state.publicInfo===null);
   assert.equal(await page.locator('.rain-total').count(),0);
   assert((await page.locator('.rainfall-card').textContent()).includes('Unavailable'));
   assert.deepEqual(errors,[]);
   results.push({viewport,live_card:true,grouped_places:true,languages:true,offline_hides_values:true,page_errors:errors});
   await context.close();
  }
  const stalled=await browser.newContext();const page=await stalled.newPage();
  const pending=[];
  await page.route('**/api/v1/public/neighborhoods/**',route=>{pending.push(route)});
  await page.goto(base+'/research');
  await page.waitForFunction(()=>state.assessment!==null&&state.csrf!==null&&state.analytics!==null,{},{timeout:10000});
  assert(await page.locator('.rain-chart').count());
  assert(pending.length>0);
  results.push({weather_request_pending:true,research_and_signed_sandbox_initialized:true});
  for(const route of pending)await route.abort().catch(()=>{});
  await stalled.close();
  fs.writeFileSync(path.resolve(__dirname,'../docs/evidence/final-browser-check.json'),JSON.stringify({checked_at:new Date().toISOString(),results},null,2));
  console.log('Final browser checks passed: live data, grouped picker, languages, offline and stalled-provider startup.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
