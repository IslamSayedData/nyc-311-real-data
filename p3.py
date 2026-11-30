import pandas as pd, numpy as np, sqlite3, re
from common import *
n=pd.read_csv('nyc311.csv',parse_dates=['created_date','closed_date']); F={'log':[]}; L=F['log']
L.append(('Raw rows (all 311 requests created 1-31 March 2024, pulled from the NYC Open Data API)',len(n)))
L.append(('Duplicate unique_key values',int(n.unique_key.duplicated().sum())))
n=n.drop_duplicates('unique_key')
L.append(('Created dates outside March 2024',int(((n.created_date<'2024-03-01')|(n.created_date>='2024-04-01')).sum())))
n['hours']=(n.closed_date-n.created_date).dt.total_seconds()/3600
neg=(n.hours<0).sum(); L.append(('Closed before created (impossible; excluded from response-time stats, kept in volume counts)',int(neg)))
nocl=n.closed_date.isna().sum(); L.append(('No closed date yet (still open; excluded from response-time stats)',int(nocl)))
L.append(('Borough "Unspecified" (kept, excluded from borough comparisons)',int((n.borough=='Unspecified').sum())))
L.append(('Missing ZIP code (kept; ZIP not used)',int(n.incident_zip.isna().sum())))
L.append(('Channel "UNKNOWN" (kept as its own value)',int((n.open_data_channel_type=='UNKNOWN').sum())))
n=n.rename(columns={'open_data_channel_type':'channel'})
db=sqlite3.connect(':memory:')
n['created_date']=n.created_date.dt.strftime('%Y-%m-%d %H:%M:%S'); n['closed_date']=pd.to_datetime(n.closed_date).dt.strftime('%Y-%m-%d %H:%M:%S')
n.drop(columns=['unique_key']).to_sql('req',db,index=False)
db.execute('CREATE TABLE req_closed AS SELECT agency,complaint_type,borough,channel,(julianday(closed_date)-julianday(created_date))*24.0 AS hours FROM req WHERE closed_date IS NOT NULL AND closed_date>=created_date')
L.append(('Requests used for response-time analysis',db.execute('select count(*) from req_closed').fetchone()[0]))
sql=open('q311.sql').read(); qs=[q.strip() for q in re.split(r'^-- (Q\d+:.*)$',sql,flags=re.M) if q.strip()]
res={}
for i in range(0,len(qs),2):
    name=qs[i]; q=qs[i+1]; cur=db.execute(q); cols=[c[0] for c in cur.description]; rows=cur.fetchall(); res[name]=(cols,rows)
    pd.DataFrame(rows,columns=cols).to_csv(f'out/p3_{name.split(":")[0].lower()}.csv',index=False)
F['res']={k:{'cols':v[0],'rows':v[1][:60]} for k,v in res.items()}
F['log']=L; F['rows']=len(n)
q1=res['Q1: volume and share by agency'][1]; q3=res[[k for k in res if k.startswith('Q3')][0]][1]; q4=res[[k for k in res if k.startswith('Q4')][0]][1]
a=pd.DataFrame(q1,columns=['agency','n','pct']).sort_values('n'); fig,ax=plt.subplots(figsize=(8,4)); ax.barh(a.agency,a.n/1e3,color=BLUE); ax.set_xlabel('Requests (thousands)'); ax.set_title('311 requests by agency, March 2024'); save(fig,'ny_agency')
a=pd.DataFrame(q3,columns=['agency','n','med']).sort_values('med'); fig,ax=plt.subplots(figsize=(8,4)); ax.barh(a.agency,a.med,color=BLUE); ax.set_xscale('log'); ax.set_xlabel('Median hours to close (log scale)'); ax.set_title('How long requests take to close, by agency')
for i,(v) in enumerate(a.med): ax.text(v,i,f' {v:.1f}h',va='center',fontsize=9)
save(fig,'ny_median')
h=pd.DataFrame(res[[k for k in res if k.startswith('Q5')][0]][1],columns=['h','n']); fig,ax=plt.subplots(figsize=(8,3.8)); ax.bar(h.h,h.n/1e3,color=BLUE); ax.set_xlabel('Hour of day created'); ax.set_ylabel('Requests (thousands)'); ax.set_title('When people file 311 requests'); save(fig,'ny_hour')
dump('p3',F)
pd.DataFrame(L,columns=['step','rows']).to_csv('out/p3_cleaning_log.csv',index=False)
for k,(c,r) in res.items(): print(k); print(r[:12])
print(L)
