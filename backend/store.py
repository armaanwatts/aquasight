"""Sandbox-only SQLite store. Synthetic records; no production data or messages."""
import sqlite3, json, os, uuid
from contextvars import ContextVar
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SANDBOX_ROOT = Path(os.environ.get('AQUASIGHT_SANDBOX_DIR', str(ROOT/'runtime'/'sandboxes')))
current_sandbox = ContextVar('aquasight_demo_sandbox', default=None)
request_database = ContextVar('aquasight_request_database', default=None)

def db_path():
 if request_database.get() is not None:
  return request_database.get()
 sid = current_sandbox.get()
 if sid is None:
  raise RuntimeError('Sandbox context missing: rejecting database access')
 # UUID validation prevents path traversal even if a caller bypasses the session middleware.
 return SANDBOX_ROOT / f'{uuid.UUID(sid)}.sqlite3'
PLACES={
 'Powai':{'lat':19.1176,'lon':72.9060},
 'Kurla':{'lat':19.0728,'lon':72.8826},
 'Andheri':{'lat':19.1197,'lon':72.8468}
}
TEAMS=[{'id':'TEAM-01','name':'Response Unit Alpha','location':'Powai','capability':'Urban drainage','available':True}, {'id':'TEAM-02','name':'Response Unit Bravo','location':'Kurla','capability':'Flood response','available':True}, {'id':'TEAM-03','name':'Response Unit Charlie','location':'Andheri','capability':'Road assessment','available':True}]
SEED=[
 ('AQ-1041','Andheri','Subway waterlogging','Water accumulating near a low-lying underpass, vehicles slowing down.','Critical','verified','DEMO CITIZEN','Road infrastructure'),
 ('AQ-1042','Kurla','Water entering residential lane','Residents have reported rising water on the approach road.','High','verified','DEMO CITIZEN','Residential flooding'),
 ('AQ-1043','Powai','Roadside waterlogging','A section of the access road has standing water after rainfall.','Moderate','pending','DEMO CITIZEN','Road waterlogging'),
]

def utcnow(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def connect():
 path=db_path()
 path.parent.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(path,check_same_thread=False,timeout=15)
 c.row_factory=sqlite3.Row
 c.execute('PRAGMA foreign_keys=ON')
 return c

def bootstrap():
 with connect() as c:
  c.executescript('''
  CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, location TEXT NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL, severity TEXT NOT NULL, status TEXT NOT NULL, reporter TEXT NOT NULL, category TEXT NOT NULL, assigned_team TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id TEXT, action TEXT NOT NULL, actor TEXT NOT NULL, at TEXT NOT NULL, detail TEXT NOT NULL, from_status TEXT, to_status TEXT);
  CREATE TABLE IF NOT EXISTS warnings(id TEXT PRIMARY KEY, incident_id TEXT NOT NULL, headline TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, approved_at TEXT);
  CREATE TABLE IF NOT EXISTS resources(id TEXT PRIMARY KEY, name TEXT NOT NULL, location TEXT NOT NULL, type TEXT NOT NULL, status TEXT NOT NULL, updated_at TEXT NOT NULL);
  ''')
  if not c.execute('SELECT COUNT(*) FROM incidents').fetchone()[0]: seed(c)

def seed(c):
 t=utcnow()
 c.executemany('INSERT INTO incidents VALUES (?,?,?,?,?,?,?,?,?,?,?)',[(i,l,title,desc,sev,status,reporter,cat,None,t,t) for i,l,title,desc,sev,status,reporter,cat in SEED])
 c.executemany('INSERT INTO resources VALUES (?,?,?,?,?,?)',[("RES-01","Powai Community Relief Point","Powai","Relief point","Availability unconfirmed",t),("RES-02","Kurla Emergency Support Desk","Kurla","Support desk","Demo available",t),("RES-03","Andheri Temporary Assistance Centre","Andheri","Assistance centre","Demo limited",t)])
 for incident in SEED: record(c,incident[0],'seeded','DEMO SYSTEM','Synthetic incident loaded for demonstration',None,incident[5])

def reset():
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  c.execute('DELETE FROM history');c.execute('DELETE FROM warnings');c.execute('DELETE FROM resources');c.execute('DELETE FROM incidents');seed(c)
 return {'ok':True,'message':'Synthetic scenario reset to its original three incidents'}

def fetch_all():
 with connect() as c:
  return [dict(x) for x in c.execute('SELECT * FROM incidents ORDER BY CASE severity WHEN "Critical" THEN 0 WHEN "High" THEN 1 WHEN "Moderate" THEN 2 ELSE 3 END,created_at DESC')]

def by_id(c,id):
 row=c.execute('SELECT * FROM incidents WHERE id=?',(id,)).fetchone()
 if not row: raise LookupError('Incident not found')
 return dict(row)

def record(c,incident_id,action,actor,detail,before=None,after=None): c.execute('INSERT INTO history(incident_id,action,actor,at,detail,from_status,to_status) VALUES (?,?,?,?,?,?,?)',(incident_id,action,actor,utcnow(),detail,before,after))

def create(report):
 if report.location not in PLACES: raise ValueError('Choose a supported demo neighborhood')
 id='AQ-'+uuid.uuid4().hex[:8].upper()
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  while c.execute('SELECT 1 FROM incidents WHERE id=?',(id,)).fetchone():id='AQ-'+uuid.uuid4().hex[:8].upper()
  t=utcnow()
  c.execute('INSERT INTO incidents VALUES (?,?,?,?,?,?,?,?,?,?,?)',(id,report.location,report.title.strip(),report.description.strip(),report.severity,'pending','DEMO CITIZEN',report.category,None,t,t))
  record(c,id,'report submitted','DEMO CITIZEN','New synthetic report, awaiting review',None,'pending')
  return by_id(c,id)

def review(id,approve,role):
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  item=by_id(c,id)
  if item['status'] != 'pending':raise ValueError('Only pending incidents may be reviewed; rejection is terminal')
  new='verified' if approve else 'rejected'
  c.execute('UPDATE incidents SET status=?,updated_at=? WHERE id=?',(new,utcnow(),id))
  record(c,id,'verified' if approve else 'rejected',role,'Officer review of a synthetic citizen report',item['status'],new)
  return by_id(c,id)

def suggest(id):
 with connect() as c:item=by_id(c,id)
 if item['status'] not in ('verified','assigned','en_route','on_site','resolved'): return {'eligible':False,'reason':'Verification required before dispatch recommendation','suggestions':[]}
 available=[dict(x) for x in TEAMS]
 priority={'Critical':3,'High':2,'Moderate':1,'Low':0}
 for team in available:team['score']=90 if team['location']==item['location'] else 62;team['reason']='Same neighborhood' if team['location']==item['location'] else 'Cross-neighborhood support (travel not modeled)'
 available.sort(key=lambda x:-x['score'])
 return {'eligible':True,'suggestions':available,'rationale':f"Heuristic ordering for {item['severity'].lower()} synthetic incident. Location and availability only; not a trained dispatch model or travel-time calculation.",'priority_level':priority.get(item['severity'],1)}

def dispatch(id,team,role):
 if team not in [t['id'] for t in TEAMS]:raise ValueError('Unknown demo team')
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  item=by_id(c,id)
  if item['status']!='verified':raise ValueError('Incident must be verified before assignment')
  c.execute('UPDATE incidents SET status="assigned",assigned_team=?,updated_at=? WHERE id=?',(team,utcnow(),id))
  record(c,id,'assigned',role,f'Simulated field assignment to {team}',item['status'],'assigned')
  return by_id(c,id)

def progress(id,status,role):
 steps={'assigned':'en_route','en_route':'on_site','on_site':'resolved'}
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  item=by_id(c,id)
  if item['assigned_team'] is None or steps.get(item['status'])!=status: raise ValueError('Invalid field status transition')
  c.execute('UPDATE incidents SET status=?,updated_at=? WHERE id=?',(status,utcnow(),id))
  record(c,id,status,role,'Simulation field status updated',item['status'],status)
  return by_id(c,id)

def events(id=None):
 with connect() as c:
  sql='SELECT * FROM history'+(' WHERE incident_id=?' if id else '')+' ORDER BY id DESC LIMIT 100'
  return [dict(x) for x in c.execute(sql,(id,) if id else ())]

def warnings():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM warnings ORDER BY created_at DESC')]

def draft_warning(id,role):
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  item=by_id(c,id)
  if item['status'] not in ('verified','assigned','en_route','on_site','resolved'):raise ValueError('Verify the report first')
  wid='WARN-'+str(uuid.uuid4())[:8].upper()
  headline=f"Unconfirmed hazard advisory draft — {item['location']}"
  body=f"DEMO ONLY: A verified SIMULATED {item['category'].lower()} report is recorded in {item['location']}. Severity noted: {item['severity']}. This text is not an official warning or advice to travel."
  c.execute('INSERT INTO warnings VALUES (?,?,?,?,?,?,?)',(wid,id,headline,body,'draft',utcnow(),None))
  record(c,id,'warning drafted',role,'Template-generated warning draft; human approval required')
  return dict(c.execute('SELECT * FROM warnings WHERE id=?',(wid,)).fetchone())

def approve_warning(id,role):
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  row=c.execute('SELECT * FROM warnings WHERE id=?',(id,)).fetchone()
  if not row:raise LookupError('Warning not found')
  if row['status']!='draft':raise ValueError('Only draft warnings can be approved')
  c.execute('UPDATE warnings SET status="approved_demo",approved_at=? WHERE id=?',(utcnow(),id))
  record(c,row['incident_id'],'warning approved',role,'Approved within sandbox only — NO external notifications sent')
  return dict(c.execute('SELECT * FROM warnings WHERE id=?',(id,)).fetchone())

def resources():
 with connect() as c:return [dict(x) for x in c.execute('SELECT * FROM resources ORDER BY location')]

def resource_update(id,status,role):
 if status not in ('Demo available','Demo limited','Demo closed','Availability unconfirmed'):raise ValueError('Invalid resource status')
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  c.execute('UPDATE resources SET status=?,updated_at=? WHERE id=?',(status,utcnow(),id))
  row=c.execute('SELECT * FROM resources WHERE id=?',(id,)).fetchone()
  if not row:raise LookupError('Resource not found')
  record(c,None,'resource updated',role,f'{id} → {status}')
  return dict(row)
