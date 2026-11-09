"""Read-only adapter for supplied AquaSight city-level rainfall research baseline.
The model is the ORIGINAL non-negative logistic regression, not an XGBoost model.
Rain D observations are shifted as documented in the source project. An issued-day
assessment uses calendar-day rainfall only through D-1. No ward forecasts.
"""
from __future__ import annotations
import json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'legacy/data'
MODEL = ROOT / 'legacy/model'
FEATURES = ['rain_0','rain_1','rain_2','sum3','sum7','sum14','sum30','cell_max_0','doy']
DISPLAY = ['Yesterday rain','Rain two days prior','Rain three days prior','Three-day rainfall','Seven-day rainfall','Fourteen-day rainfall','Thirty-day rainfall','Max grid-cell rainfall','Seasonal timing']
DISCLAIMER = 'Research estimate for historical Mumbai-wide event onset. Not a live, ward-level, or official warning.'

class ResearchBaseline:
    def __init__(self):
        self.metadata=json.loads((MODEL/'metadata.json').read_text())
        self.model=json.loads((MODEL/'model.json').read_text())
        self.calib=json.loads((MODEL/'calibration.json').read_text())
        for filename, checksum in self.metadata['sha256'].items():
            if hashlib.sha256((MODEL/filename).read_bytes()).hexdigest() != checksum: raise ValueError('original model integrity check failed')
        original = pd.read_csv(DATA/'imd_daily_rainfall.csv', parse_dates=['date']).set_index('date').sort_index()
        original=original.reindex(pd.date_range(original.index.min(),original.index.max(),freq='D'))
        raincols=['rainfall_mumbai_mean_mm','rainfall_19.00_72.75_mm','rainfall_19.00_73.00_mm','rainfall_19.25_72.75_mm','rainfall_19.25_73.00_mm']
        r=original[raincols].shift(-1)
        r.columns=['rain','c0','c1','c2','c3']
        r['cell_max']=r[['c0','c1','c2','c3']].max(axis=1,skipna=False)
        self.rain=r
        lag=r['rain'].shift(1)
        lag_cm=r['cell_max'].shift(1)
        f=pd.DataFrame(index=r.index)
        f['rain_0']=lag; f['rain_1']=lag.shift(1); f['rain_2']=lag.shift(2)
        for days in (3,7,14,30): f[f'sum{days}']=lag.rolling(days,min_periods=days).sum()
        f['cell_max_0']=lag_cm; f['doy']=r.index.dayofyear.astype(float)
        self.features=f[FEATURES]
        events=pd.read_csv(DATA/'imd_flood_events_mumbai_strict.csv', parse_dates=['start_date'])
        self.events=set(pd.DatetimeIndex(events[events.start_date.dt.month.isin([6,7,8,9])].start_date))
        self.metrics=json.loads((ROOT/'legacy/reports/metrics.json').read_text())
        self.years=[int(y) for y in sorted({x.year for x in self.features.dropna().index if x.month in (6,7,8,9)})]
    def _predict(self, x: np.ndarray):
        m=self.model
        transformed=np.concatenate([np.log1p(np.clip(x[:-1],0,None)),[np.sin(2*np.pi*x[-1]/365.25),np.cos(2*np.pi*x[-1]/365.25)]])
        z=(transformed-np.array(m['mu']))/np.array(m['sd'])
        coefs=np.array(m['coef'])
        raw=float(1/(1+np.exp(-(z@coefs+m['intercept']))))
        prob=float(np.interp(raw,self.calib['x'],self.calib['y']))
        contrib=z*coefs
        effects=list(contrib[:8])+[float(sum(contrib[8:10]))]
        ranked=sorted([{'feature':name,'value':round(float(val),1),'effect':round(float(eff),3)} for name,val,eff in zip(DISPLAY,x,effects)],key=lambda v:-abs(v['effect']))[:4]
        t=self.metadata['thresholds']
        cls='Critical' if raw>=t['Critical'] else 'High' if raw>=t['High'] else 'Moderate' if raw>=t['Moderate'] else 'Low'
        return cls,min(prob,float(self.metadata['probability_display_cap'])),ranked
    def assessment(self, date='2022-07-15'):
        try: d=pd.Timestamp(date).normalize()
        except Exception: raise ValueError('Expected YYYY-MM-DD date')
        if d.month not in (6,7,8,9) or d not in self.features.index: raise ValueError('Choose a June–September date from the historical data record')
        f=self.features.loc[d]
        if f.isna().any(): return {'date':str(d.date()),'available':False,'reason':'Required rainfall history contains gaps','disclaimer':DISCLAIMER}
        cls,p,drivers=self._predict(f.to_numpy(float))
        tr=self.metadata['split']['test']
        observed=self.rain.rain.get(d)
        return {'date':str(d.date()),'available':True,'risk_class':cls,'probability':round(p,5),'drivers':drivers,'rain_yesterday_mm':round(float(f.iloc[0]),1),'rain_observed_on_date_mm':None if pd.isna(observed) else round(float(observed),1),'flood_event_started':bool(d in self.events),'held_out':bool(tr[0]<=d.year<=tr[1]),'model_version':self.metadata['model_version'],'scope':'Mumbai city-level, daily historical onset','horizon':'Day-ahead research (previous-day measured rainfall, no weather forecast)','disclaimer':DISCLAIMER,'source':'IMD historical rainfall and IMD flood-event inventory','probability_caveat':'Calibrated historical event-onset probability; not a neighborhood forecast.'}
    def series(self,year=2022):
        if year not in self.years: raise ValueError('Historical year not available')
        ix=pd.date_range(f'{year}-06-01',f'{year}-09-30')
        days=[]
        for d in ix:
            features=self.features.loc[d]
            if features.isna().any(): cls=None; prob=None
            else: cls,prob,_=self._predict(features.to_numpy(float))
            rain=self.rain.rain.get(d)
            days.append({'date':str(d.date()),'rain':None if pd.isna(rain) else round(float(rain),1),'risk':cls,'probability':prob,'event':bool(d in self.events)})
        return {'year':year,'days':days,'scope':'Mumbai city-level historical data'}
    def evidence(self):
        test=self.metrics['results']['lead1_day_ahead_no_forecast']['test']
        return {'kind':'Original non-negative logistic regression','model_version':self.metadata['model_version'],'held_out_period':'2017–2023','test_days':test['n'],'test_events':test['events'],'prauc':round(test['ap']['model'],3),'rainfall_baseline_prauc':round(test['ap']['persistence_rain_0'],3),'uncertainty':'Confidence intervals overlap: no established improvement over rainfall persistence.','source':'Bundled model card and metrics.json','future_horizons':'1–72 h targets are NOT yet validated.','model_scope':'Mumbai city-level daily historical event onset, not local/real-time.'}
