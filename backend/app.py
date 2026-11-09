"""AquaSight 2.0 Stage-2 prototype.
Runs historical model read-only and isolated synthetic emergency operations.
There are NO real government accounts, public warning sends, or live flood forecasts.
"""
import json, logging, os, hmac
import tempfile
from urllib.parse import urlparse
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import store, sessions
from .research import ResearchBaseline
from . import hosting, hosted_demo

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web'
app=FastAPI(title='AquaSight 2.0 — Research & Simulation Prototype',version='0.4.0',
            docs_url=None if hosting.serverless() else '/api/docs',
            redoc_url=None, openapi_url=None if hosting.serverless() else '/openapi.json')
hosting.signing_key()  # Hosted instances fail closed without a stable environment secret.

try:
 research=ResearchBaseline(); model_error=None
except Exception as exc:
 research=None;model_error='Historical research is temporarily unavailable'
 logging.exception('Historical model unavailable')

class Report(BaseModel):
 location:str
 title:str=Field(min_length=6,max_length=90)
 description:str=Field(min_length=12,max_length=600)
 severity:str=Field(pattern='^(Low|Moderate|High|Critical)$')
 category:str=Field(default='Road waterlogging',max_length=50)
class Review(BaseModel):
 approved:bool
class Assignment(BaseModel):
 team_id:str
class StatusUpdate(BaseModel):
 status:str
class ResourceUpdate(BaseModel):
 status:str

class RoleSwitch(BaseModel):
 role: str

@app.middleware('http')
async def sandbox_boundary(request: Request, call_next):
 if not request.url.path.startswith('/api/v1/demo'):
  return await call_next(request)
 previous = sessions.verify(request.cookies.get(sessions.COOKIE, ''))
 session = previous or sessions.create()
 request.state.demo = session
 token = store.current_sandbox.set(session['sid'])
 scratch = tempfile.TemporaryDirectory(prefix='aquasight-demo-') if hosting.serverless() else None
 database_token = store.request_database.set(Path(scratch.name) / 'demo.sqlite3') if scratch else None
 try:
  if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
   origin = request.headers.get('origin')
   if origin and (urlparse(origin).netloc != request.headers.get('host') or urlparse(origin).scheme not in ('http','https')):
    return JSONResponse({'detail': 'Cross-origin demo writes are blocked'}, status_code=403)
   supplied = request.headers.get('x-demo-csrf', '')
   if not hmac.compare_digest(supplied, session['csrf']):
    return JSONResponse({'detail': 'Invalid demo session CSRF token'}, status_code=403)
  store.bootstrap()
  if scratch and previous:
   try:
    hosted_demo.restore(request.cookies.get(hosted_demo.COOKIE, ''), session)
   except hosted_demo.DemoStateError as exc:
    return JSONResponse({'detail': str(exc)}, status_code=409)
  response = await call_next(request)
  selected = getattr(request.state, 'next_demo', session)
  if scratch and response.status_code < 400 and (previous is None or request.method != 'GET'):
   try:
    state_cookie = hosted_demo.encode(selected)
   except hosted_demo.DemoStateError as exc:
    return JSONResponse({'detail': str(exc)}, status_code=413)
   response.set_cookie(hosted_demo.COOKIE, state_cookie, httponly=True,
                       secure=True, samesite='strict', max_age=sessions.TTL, path='/api/v1/demo')
  if previous is None or selected is not session:
   response.set_cookie(sessions.COOKIE, sessions.sign(selected), httponly=True,
                       secure=hosting.serverless() or request.url.scheme == 'https', samesite='strict',
                       max_age=sessions.TTL, path='/')
  response.headers['Cache-Control'] = 'no-store'
  return response
 finally:
  if database_token is not None:
   store.request_database.reset(database_token)
  if scratch:
   scratch.cleanup()
  store.current_sandbox.reset(token)

def role_check(request: Request, allowed):
 role = request.state.demo['role']
 if role not in allowed:
  raise HTTPException(403, 'This sandbox identity is not authorized for that action')
 return role

@app.get('/api/v1/demo/session')
def demo_session(request: Request):
 s = request.state.demo
 return {'role': s['role'], 'csrf': s['csrf'], 'environment': 'private synthetic sandbox',
         'storage': 'signed browser cookie; 12-hour fictional exercise, not durable; concurrent tabs use last-write-wins' if hosting.serverless() else 'local demo SQLite',
         'note': 'Role switching is a demo-only impersonation feature, not real identity verification.'}

@app.post('/api/v1/demo/session/role')
def switch_demo_role(payload: RoleSwitch, request: Request):
 if payload.role not in sessions.ROLES:
  raise HTTPException(422, 'Unknown demonstration role')
 selected = sessions.create(role=payload.role, sandbox=request.state.demo['sid'])
 request.state.next_demo = selected
 return {'role': selected['role'], 'csrf': selected['csrf'], 'environment': 'private synthetic sandbox'}

from .live.routes import router as live_router
app.include_router(live_router)


def call(fn,*args):
 try:return fn(*args)
 except LookupError as e:raise HTTPException(404,str(e))
 except ValueError as e:raise HTTPException(422,str(e))

@app.get('/health')
def health(): return {'ok':True,'research_model_loaded':research is not None,'sandbox':'SIMULATED','external_notifications_enabled':False}

@app.get('/health/ready')
def readiness():
 return JSONResponse({'ready': research is not None, 'emergency_use_approved': False}, status_code=200 if research else 503)

@app.get('/api/v1/status')
def status():return {'mode':'DEMO / RESEARCH ONLY','environment':'hosted fictional demonstration' if hosting.serverless() else 'isolated local synthetic sandbox','model_loaded':research is not None,'model_error':model_error,'unsupported':['Validated 1–72 hour forecasts','Real-time flood service','Official dispatch','Actual SMS/WhatsApp alerts','Neighborhood-level probabilities'],'data_sources':['Open-Meteo model-based weather (not an official IMD observation)','Bundled historical IMD rainfall','Bundled IMD historical event labels','BMC ward boundaries'],'disclaimer':'Not an official warning system. This platform is for hackathon research and simulated operations.'}

@app.get('/api/v1/research/assessment')
def assessment(date:str='2022-07-15'):
 if research is None:raise HTTPException(503,model_error or 'Historical model unavailable')
 return call(research.assessment,date)

@app.get('/api/v1/research/series')
def series(year:int=2022):
 if research is None:raise HTTPException(503,model_error or 'Historical model unavailable')
 return call(research.series,year)

@app.get('/api/v1/research/evidence')
def evidence():
 if research is None:raise HTTPException(503,model_error or 'Historical model unavailable')
 return research.evidence()

@app.get('/api/v1/research/years')
def years():return {'years':research.years if research else []}

@app.get('/api/v1/map/wards')
def wards():
 path=ROOT/'legacy/data/bmc_wards.geojson'
 return JSONResponse(json.loads(path.read_text()))

@app.get('/api/v1/map/places')
def places():return {'places':[{'name':key,**value} for key,value in store.PLACES.items()],'local_predictions':'unavailable; no validated location-specific flood labels yet'}

@app.get('/api/v1/demo/incidents')
def incidents():return {'items':store.fetch_all(),'mode':'SIMULATED'}

@app.post('/api/v1/demo/incidents')
def report_create(payload:Report, request: Request):
 role_check(request,{'citizen'})
 return call(store.create,payload)

@app.post('/api/v1/demo/incidents/{id}/review')
def review(id:str,payload:Review,request: Request):
 role = role_check(request,{'verification','admin'})
 return call(store.review,id,payload.approved,role)

@app.get('/api/v1/demo/incidents/{id}/suggestions')
def suggestions(id:str):return call(store.suggest,id)

@app.post('/api/v1/demo/incidents/{id}/assign')
def assign(id:str,payload:Assignment,request: Request):
 role = role_check(request,{'dispatcher','admin'})
 return call(store.dispatch,id,payload.team_id,role)

@app.post('/api/v1/demo/incidents/{id}/progress')
def progress(id:str,payload:StatusUpdate,request: Request):
 role = role_check(request,{'field','admin'})
 return call(store.progress,id,payload.status,role)

@app.get('/api/v1/demo/history')
def history(incident_id:str|None=None):return {'items':store.events(incident_id),'mode':'SIMULATED'}

@app.get('/api/v1/demo/teams')
def teams():return {'items':store.TEAMS,'mode':'SIMULATED'}

@app.get('/api/v1/demo/warnings')
def warnings():return {'items':store.warnings(),'delivery':'sandbox only; no SMS, email, push, or WhatsApp'}

@app.post('/api/v1/demo/incidents/{id}/warnings')
def draft_warning(id:str,request: Request):
 role = role_check(request,{'verification','admin'})
 return call(store.draft_warning,id,role)

@app.post('/api/v1/demo/warnings/{id}/approve')
def approve_warning(id:str,request: Request):
 role = role_check(request,{'admin'})
 return call(store.approve_warning,id,role)

@app.get('/api/v1/demo/resources')
def resources():return {'items':store.resources(),'mode':'SIMULATED','availability_verified':False}

@app.post('/api/v1/demo/resources/{id}')
def resource_update(id:str,payload:ResourceUpdate,request: Request):
 role = role_check(request,{'admin'})
 return call(store.resource_update,id,payload.status,role)

@app.post('/api/v1/demo/reset')
def reset(request: Request):
 role_check(request,{'admin'})
 return store.reset()

@app.get('/api/v1/demo/analytics')
def analytics():
 inc=store.fetch_all()
 statuses={k:sum(1 for i in inc if i['status']==k) for k in ['pending','verified','assigned','en_route','on_site','resolved','rejected']}
 return {'mode':'SIMULATED','total':len(inc),'status_counts':statuses,'open':sum(1 for i in inc if i['status'] not in ['resolved','rejected']),'critical':sum(1 for i in inc if i['severity']=='Critical'),'locations':{k:sum(1 for i in inc if i['location']==k) for k in store.PLACES}}

app.mount('/assets',StaticFiles(directory=WEB/'assets'),name='assets')
@app.get('/manifest.webmanifest')
def manifest():return FileResponse(WEB/'manifest.webmanifest',media_type='application/manifest+json')
@app.get('/sw.js')
def sw():return FileResponse(WEB/'sw.js',media_type='application/javascript')
@app.get('/favicon.svg')
def icon():return FileResponse(WEB/'favicon.svg',media_type='image/svg+xml')
@app.get('/{full_path:path}')
def frontend(full_path:str):
 if full_path.startswith('api/'):raise HTTPException(404,'API endpoint not found')
 if full_path not in ('', 'citizen', 'research', 'demo', 'command', 'field', 'about'):
  raise HTTPException(404,'Page not found')
 return FileResponse(WEB/'index.html')

from .security import SecurityBoundary
app.add_middleware(SecurityBoundary)
