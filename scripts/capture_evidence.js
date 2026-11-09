// Genuine browser/API captures. No route interception or provider fixtures.
const fs=require('node:fs');
const path=require('node:path');
const {launch,base}=require('./browser_helpers.cjs');
(async()=>{
 const browser=await launch();
 const out=path.resolve(__dirname,'../docs/evidence');fs.mkdirSync(out,{recursive:true});
 const errors=[];
 for(const viewport of [{width:1440,height:1080},{width:390,height:844}]){
  const context=await browser.newContext({viewport});const page=await context.newPage();
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base+'/citizen');await page.waitForFunction(()=>(state.publicInfo!==null||state.publicInfoError!==null)&&state.assessment!==null&&state.wards!==null);
  for(const name of ['Powai','Bandra','Thane','Navi Mumbai (Vashi)']){
   await page.selectOption('#place-switch',name);
   await page.waitForFunction(n=>state.publicInfo?.location===n||state.publicInfoError,name);
   await page.locator('.rainfall-card').evaluate(el=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-85));
   await page.screenshot({path:path.join(out,`${name.replace(/[^a-z]/gi,'_')}-${viewport.width}.png`),fullPage:true});
   await page.locator('.rainfall-card').evaluate(el=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-85));
   await page.screenshot({path:path.join(out,`${name.replace(/[^a-z]/gi,'_')}-${viewport.width}-viewport.png`)});
   if(viewport.width===1440&&['Powai','Thane'].includes(name)){
    const app=await (await page.request.get(base+'/api/v1/public/neighborhoods/'+encodeURIComponent(name))).json();
    if(app.weather?.status!=='current')throw new Error('Cannot compare unavailable '+name);
    const url=app.weather.provenance;
    const direct=await (await page.request.get(url)).json();
    const anchor=Date.parse(app.weather.reference_time)/1000;
    const actual={};
    for(const [key,a,b] of [['last_3h',-3,0],['last_24h',-24,0],['next_6h',0,6],['next_24h',0,24]]){
     const indices=direct.hourly.time.map((t,i)=>t>anchor+a*3600&&t<=anchor+b*3600?i:-1).filter(i=>i>=0);
     if(indices.length!==b-a)throw new Error('Direct response lacks coverage');
     actual[key]=Math.round(indices.reduce((v,i)=>v+direct.hourly.precipitation[i],0)*1000)/1000;
     if(actual[key]!==app.weather.totals[key].value)throw new Error('Direct comparison mismatch '+name+' '+key);
    }
    fs.writeFileSync(path.join(out,`comparison-${name}.json`),JSON.stringify({checked_at:new Date().toISOString(),app:app.weather,direct_url:url,direct,independent_totals:actual,match:true},null,2));
   }
  }
  await context.close();
 }
 if(process.env.AQUASIGHT_OUTAGE_URL){
  const page=await browser.newPage({viewport:{width:1440,height:1080}});
  await page.goto(process.env.AQUASIGHT_OUTAGE_URL+'/citizen');await page.waitForFunction(()=>state.publicInfo!==null);
  const w=await page.evaluate(()=>state.publicInfo.weather);
  if(w.status!=='unavailable'||w.reason!=='forced_failure')throw new Error('Outage flag not active');
  if(await page.locator('.rain-total').count())throw new Error('Outage exposed stale values');
  await page.locator('.rainfall-card').evaluate(el=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-85));await page.screenshot({path:path.join(out,'outage.png'),fullPage:true});
 }
 fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify({page_errors:errors,captured_at:new Date().toISOString()},null,2));
 await browser.close();if(errors.length)throw new Error(errors.join('\n'));
 console.log('Browser captures and independent comparisons passed.');
})().catch(e=>{console.error(e);process.exit(1)});
