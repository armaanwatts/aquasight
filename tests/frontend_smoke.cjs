// Optional frontend render smoke test, no browser or npm dependencies required.
// Run with: node tests/frontend_smoke.cjs
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const src = fs.readFileSync(require('node:path').join(__dirname, '..', 'web/assets/app.js'), 'utf8');
const prefix = src.split("document.addEventListener('submit',")[0];
assert(prefix.length < src.length, 'Frontend entrypoint not found');
const sandbox = {location:{pathname:'/citizen'},navigator:{},console,history:{pushState(){}}, window:{scrollTo(){}},setTimeout(){} };
vm.createContext(sandbox);
vm.runInContext(prefix, sandbox);
function render(code){return vm.runInContext(code, sandbox)}
render("state.publicInfo={current_local_conditions:'unavailable',official_alert_feed_connected:false}");
const publicPage = render('citizen()');
assert(publicPage.includes('Current local flood conditions unavailable'));
assert(publicPage.includes('Unavailable does not mean safe'));
assert(!publicPage.includes('Incident Priority Queue'));
assert(!publicPage.includes('Submit a fictional waterlogging report'));
render("state.publicInfo=null;state.publicInfoError='Network down'");
assert(render('citizen()').includes('Unable to check local information'), 'Network failure must not be represented as successful data retrieval');
render("state.publicInfo={current_local_conditions:'unavailable'};state.publicInfoError=null;state.lang='hi'");
assert(render('citizen()').includes('जानकारी उपलब्ध नहीं'), 'Hindi safety messaging must be available');
render("state.lang='en'");
render("state.role='admin'; state.incidents=[]; state.resources=[]; state.warnings=[];");
render("state.section='alerts'");
assert(render('command()').includes('Warning Approval Desk'), 'Alerts panel must be reachable');
render("state.section='resources'");
assert(render('command()').includes('Emergency Resource Directory'), 'Resources panel must be reachable');
render("state.section='overview'; state.selectedIncident='AQ-TEST'; state.incidents=[{id:'AQ-TEST',title:'Test report',description:'Fictional report',location:'Powai',severity:'High',status:'rejected',assigned_team:null,category:'Road waterlogging'}]");
const rejected = render('incidentDetail()');
assert(!rejected.includes('data-action="verify"'), 'Rejected cases must not offer verification');
render("state.role='observer'; state.incidents[0].status='pending'");
assert(!render('incidentDetail()').includes('data-action="verify"'), 'Observer must not see privileged button');
render("state.role='verification'");
assert(render('incidentDetail()').includes('data-action="verify"'), 'Officer must see the appropriate action');
console.log('Frontend rendering smoke tests passed: citizen status, panel tabs, role visibility, terminal state.');
// Connected data fixtures exist only in tests; all provider text must be escaped.
render(`state.publicInfoError=null; state.publicInfo={location:'Powai',current_local_conditions:'current',
 providers:[{provider:'IMD',product:'current_wx',configured:true,status:'current',last_success_at:'2026-07-01T06:00:00Z'}],
 verified_current_observations:[{provider:'IMD',product:'current_wx',measurement_type:'temperature',value:28,unit:'deg C',
 station:{name:'Test station',id:'TEST',distance_km:2,latitude:19,longitude:73},freshness:'current',source_status:'current',
 observed_or_issued_at:'2026-07-01T05:30:00Z',last_success_at:'2026-07-01T06:00:00Z',limitations:['Station only']}],
 official_warnings:[{issuing_authority:'IMD',text:'<script>alert(1)</script>',station:{name:'Test station',distance_km:2},
 observed_or_issued_at:'2026-07-01T05:30:00Z',valid_from:'2026-07-01T05:30:00Z',valid_until:'2026-07-01T08:30:00Z'}]}`);
let connected=render('citizen()');
assert(connected.includes('Current station observations available'));
assert(connected.includes('Test station')&&connected.includes('2 km'));
assert(connected.includes('11:00')&&connected.includes('IST'));
assert(connected.includes('&lt;script&gt;')&&!connected.includes('<script>'));
assert(connected.includes('Unavailable does not mean safe'));
for(const [status,title] of [['stale','Stale observations'],['partial','Partial information'],['feed_error','Feed error']]){
 render(`state.publicInfo.current_local_conditions='${status}';state.publicInfo.providers[0].status='${status}'`);
 const html=render('citizen()');
 assert(html.includes(title));
 assert(html.includes('Unavailable does not mean safe'));
 assert(!html.includes('Current station observations available'));
}
console.log('Live frontend smoke tests passed: connected, stale, partial, feed error, IST, text escaping.');
// Citizen place options are supplied by the single backend JSON registry.
const places=JSON.parse(fs.readFileSync(require('node:path').join(__dirname,'..','backend/places.json'),'utf8'));
render('state.places='+JSON.stringify(places));
const picker=render('groupedPlaces()');
assert(picker.includes('optgroup label="Mumbai"'));
assert(picker.includes('Mumbai Metropolitan Region'));
assert(picker.includes('Navi Mumbai (Vashi)')&&picker.includes('Bandra'));
render(`state.publicInfoError=null;state.publicInfo.weather={status:'current',fetched_at:new Date().toISOString(),max_age_seconds:5400,
 totals:{last_3h:{value:3,unit:'mm',kind:'model_past_estimate',valid_from:'2026-07-01T03:00:00Z',valid_until:'2026-07-01T06:00:00Z'}},
 requested_point:{latitude:19.1176,longitude:72.906},grid_point:{latitude:19.1,longitude:72.9},hourly:[]}`);
let rainfall=render('rainfallCard(state.publicInfo)');
assert(rainfall.includes('Model-based weather data (Open-Meteo). Not an official IMD observation.'));
assert(rainfall.includes('Rainfall information only. For warnings, follow official IMD / BMC / NDMA channels.'));
assert(rainfall.includes('Updated 0 min ago')&&rainfall.includes('Point model value'));
for(const lang of ['hi','mr']){
 render(`state.lang='${lang}'`);
 assert(!render('rainfallCard(state.publicInfo)').includes('Last 3 h'));
 assert(render('groupedPlaces()').includes('मुंबई'));
}
render("state.lang='en';state.publicInfo.weather.status='unavailable';state.publicInfo.weather.reason='forced_failure'");
rainfall=render('rainfallCard(state.publicInfo)');
assert(rainfall.includes('Unavailable')&&rainfall.includes('Outage demonstration enabled'));
assert(!rainfall.includes('rain-total'));
render("state.publicInfo.weather.status='current';state.publicInfo.weather.fetched_at='2020-01-01T00:00:00Z'");
assert(!render('rainfallCard(state.publicInfo)').includes('rain-total'),'Stale values must be hidden in the browser too');
console.log('Grouped places, model-source labeling, translations and fail-closed rainfall rendering passed.');
// Exact age cutoffs must not use the displayed, rounded-down minute count.
render("state.publicInfo.weather.status='current';state.publicInfo.weather.max_age_seconds=5400;state.publicInfo.weather.fetched_at=new Date(Date.now()-5401000).toISOString()");
assert(!render('rainfallCard(state.publicInfo)').includes('rain-total'),'A value one second beyond freshness must be hidden');
render("state.publicInfo.weather.fetched_at=new Date(Date.now()+600000).toISOString()");
assert(!render('rainfallCard(state.publicInfo)').includes('rain-total'),'Unexpected future fetch times must not appear current');
// Presentation identity and roadmap are visible without proposing unvalidated features as live.
const aboutHtml=render('about()');
for(const name of ['Prabhat Potdar','Arman','Shantanu','Nisarg','Shipa Gite','University of York, Mumbai Campus'])assert(aboutHtml.includes(name));
assert(aboutHtml.includes('Emergency deployment: NO-GO'));
assert(aboutHtml.includes('signed, readable browser cookie'));
render('state.series={year:2021,days:[]}');
assert(render('rainChart()').includes('2021 Mumbai Monsoon Rainfall'));
assert(!render('rainChart()').includes('2022 Mumbai Monsoon Rainfall'));
assert(src.includes("'/api/v1/research/series?year='+encodeURIComponent(date.slice(0,4))"));
console.log('Presentation team, honest roadmap, hosted storage disclosure and selected-year chart passed.');
// A stalled weather provider must not block research or the signed demo session.
render(`globalThis.started=[];
 render=()=>{};
 loadCitizenInfo=()=>new Promise(()=>{});
 api=async path=>path.includes('/places')?{places:[]}:{role:'observer',csrf:'test-only'};
 refresh=async()=>started.push('sandbox');
 loadResearch=async()=>started.push('research');`);
Promise.race([
 render('initialize()').then(()=>{
  assert.deepEqual(Array.from(render('started')),['sandbox','research']);
  assert.equal(render('state.csrf'),'test-only');
  console.log('Exact freshness cutoff and startup independence checks passed.');
 }),
 new Promise((_,reject)=>setTimeout(()=>reject(new Error('Weather request blocked app initialization')),250))
]).catch(error=>{console.error(error);process.exitCode=1});
