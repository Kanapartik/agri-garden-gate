"""Read-only import. Private output must never be placed under public/ or committed."""
import sys,json,hashlib,collections,datetime,statistics
import openpyxl
src,out=sys.argv[1:3]
w=openpyxl.load_workbook(src,read_only=True,data_only=True)
def table(name,header=4,width=None):
 rows=w[name].iter_rows(min_row=header,values_only=True);cols=list(next(rows));n=width or next((i for i in range(len(cols)-1,-1,-1) if cols[i] is not None),-1)+1;cols=cols[:n]
 return cols,[list(r[:n]) for r in rows if r[0] is not None]
hc,hh=table('D1 HH Analysis Data',width=43);ec,ent=table('D2 ENT Analysis Data',width=32)
# Ward is deliberately omitted. These datasets already exclude names, phones and GPS.
for cols,rows in [(hc,hh),(ec,ent)]:
 idx=cols.index('Ward');cols.pop(idx)
 for r in rows:r.pop(idx)
assert len(hh)==2667 and len(ent)==256
assert len({r[0] for r in hh})==len(hh) and len({r[0] for r in ent})==len(ent)
qs={};duplicates=[]
s=w['D4 Thematic Evidence']
for row in s.iter_rows(min_row=5,max_col=10,values_only=True):
 theme,instrument,label,kind,option,lga,n,base,pct,unit=row
 if not instrument or label is None or option is None:continue
 key=(instrument,label,kind,theme);q=qs.setdefault(key,{'instrument':instrument,'label':label,'type':kind,'theme':theme,'unit':unit,'lgas':{}})
 loc=q.setdefault('statewide',{'base':base,'counts':{}}) if lga=='All LGAs' else q['lgas'].setdefault(lga or 'Unknown LGA',{'base':base,'counts':{}})
 assert loc['base']==base,(key,lga,loc['base'],base)
 if option in loc['counts']:duplicates.append((key,lga,option))
 assert isinstance(n,(int,float)) and isinstance(base,(int,float)) and 0<=n<=base,(key,lga,n,base)
 loc['counts'][str(option)]=n
assert not duplicates,duplicates[:5]
questions=[]
for i,q in enumerate(qs.values()):
 q['id']='Q'+str(i+1)
 if 'statewide' in q:
  total=sum(x['base'] for x in q['lgas'].values());delta=q['statewide']['base']-total
  differences={option:n-sum(x['counts'].get(option,0) for x in q['lgas'].values()) for option,n in q['statewide']['counts'].items()}
  allowed=2 if q['instrument']=='Focus group discussion' else 0
  q['reconciliation']={'statewideBase':q['statewide']['base'],'lgaBaseSum':total,'baseDifference':delta,'requiresVerification':not(0<=delta<=allowed) or any(not(0<=d<=max(0,delta)) for d in differences.values())}
 questions.append(q)
pc,profiles=table('D3 LGA Profile Data',width=26)
coverage=[]
for r in w['D6 Supporting Data'].iter_rows(min_row=6,max_row=36,max_col=5,values_only=True):
 if isinstance(r[1],(int,float)):coverage.append(list(r))
# Tables describing analytical proposals are retained separately from observations.
oc,opportunities=table('28 Development Opportunities',width=17)
clusters=[];cluster_cols=[]
for r in w['10e CFC Clusters'].iter_rows(max_col=16,values_only=True):
 if r[0]=='Cluster / belt' or (isinstance(r[0],str) and r[0].lower().startswith('cluster') and r[1]):cluster_cols=list(r)
 elif isinstance(r[4],(int,float)) and isinstance(r[0],str):clusters.append(list(r))
quality=[]
for r in w['29 Data Quality & Gaps'].iter_rows(min_row=6,max_col=6,values_only=True):
 if r[0] and r[1] and r[2] and r[3]:quality.append(list(r))
snapshot={'meta':{'id':'jaip-2026-11-26','title':'Jigawa livelihood and economic assessment','sourceFile':src.split('/')[-1],'sha256':hashlib.sha256(open(src,'rb').read()).hexdigest(),'dataThrough':'2026-11-26','exportDate':'2026-11-27','importedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sampling':'Purposive sample; findings describe respondents, not population estimates.','instruments':{'Household survey':2667,'Enterprise assessment':256,'Key informant interview':634,'Focus group discussion':80},'lineage':{'households':'D1 HH Analysis Data!A4:AQ2671 (Ward omitted)','enterprises':'D2 ENT Analysis Data!A4:AF260 (Ward omitted)','questions':'D4 Thematic Evidence!A4:J73473','coverage':'D6 Supporting Data!A5:E36','profiles':'D3 LGA Profile Data!A4:Z31','opportunities':'28 Development Opportunities; analyst proposals, not funding approvals','quality':'29 Data Quality & Gaps'}},'households':{'columns':hc,'rows':hh},'enterprises':{'columns':ec,'rows':ent},'questions':questions,'coverage':coverage,'profiles':{'columns':pc,'rows':profiles},'opportunities':{'columns':oc,'rows':opportunities},'clusters':clusters,'quality':quality}
# No cached formula values are used for derived dashboard KPIs.
hd=[dict(zip(hc,r)) for r in hh];ed=[dict(zip(ec,r)) for r in ent]
control={'households':len(hd),'enterprises':len(ed),'incomeValid':sum(r['Monthly_income_NGN'] is not None for r in hd),'incomeMedian':statistics.median(r['Monthly_income_NGN'] for r in hd if r['Monthly_income_NGN'] is not None),'credit':sum(r['Fin_Credit']==1 for r in hd),'registered':sum(str(r['Registered']).startswith('Yes') for r in ed),'lossValid':sum(r['Postharvest_loss_pct'] is not None for r in hd),'questionCount':len(questions),'coverage':coverage,'questionThemes':dict(collections.Counter(q['theme'] for q in questions))}
with open(out,'w') as f:json.dump(snapshot,f,ensure_ascii=False,separators=(',',':'),default=str)
print(json.dumps(control,ensure_ascii=False))
