import duckdb, numpy as np, pandas as pd, json
from scipy import stats
db=duckdb.connect('zippto.duckdb'); q=lambda s:db.execute(s).df()
o=q("select order_id,customer_id,store_id,o.city,ts,hr,period,post,gmv,discount,refunded,net_revenue,rider_cost,delivered_minutes<=promised_minutes on_time,experiment_group grp from orders_f o join experiment using(customer_id)")
o['week']=(o.ts.dt.normalize()-pd.Timestamp('2026-08-03')).dt.days//7+1
o['band']=pd.cut(o.hr,[-1,3,5,11,17,21,23],labels=['00-04','04-06','06-12','12-18','18-22','22-24']).astype(str)
cost=q("select * from night_cost").set_index('city').cost/8
n=o.post&(o.period=='night')
o['store_cost']=0.0
o.loc[n,'store_cost']=o[n].city.map(cost)/o[n].groupby(['city','week']).order_id.transform('size')
o['margin']=o.net_revenue-o.rider_cost-7-o.store_cost
o.to_parquet('dashboard_data.parquet',index=False,compression='zstd')
p=o[o.post]
print(p.groupby(['band','city']).margin.mean().unstack().round(1))
print(p.groupby('band').margin.mean().round(2))
g=p[p.period=='night'].assign(pre=lambda d:d.margin+d.store_cost)
print(g.groupby('grp')[['pre','margin','gmv','discount']].mean(), 'per store night',len(g)/896,'breakeven',2300/g.pre.mean(),2300/g[g.grp=='control'].pre.mean())
a=q("select customer_id,experiment_group grp,city,signup_date from experiment join customers using(customer_id)")
def add(name,s): a[name]=a.customer_id.map(s).fillna(0)
N=p[p.period=='night'];add('freq',N.groupby('customer_id').size());a['conv']=(a.freq>0)*1.0
add('margin',p.groupby('customer_id').margin.sum()+0);add('day',p[p.period=='day'].groupby('customer_id').size());add('pre',o[~o.post].groupby('customer_id').size())
a['tenure']=(pd.Timestamp('2026-09-28')-pd.to_datetime(a.signup_date)).dt.days
def test(x,y):
    d=x.mean()-y.mean();se=np.sqrt(x.var()/len(x)+y.var()/len(y))
    return [x.mean(),y.mean(),d,d-1.96*se,d+1.96*se,stats.ttest_ind(x,y,equal_var=False).pvalue]
for m in ['pre','tenure','conv','freq','day','margin']: print(m,np.round(test(a[a.grp=='free_delivery'][m],a[a.grp=='control'][m]),5))
print('city chi p',stats.chi2_contingency(pd.crosstab(a.city,a.grp)).pvalue)
# AOV: customer-clustered ratio estimate among night buyers
s=N.groupby(['grp','customer_id']).gmv.agg(['sum','size'])
r={}
for k in ['free_delivery','control']:
    t=s.loc[k];R=t['sum'].sum()/t['size'].sum();r[k]=(R,((t['sum']-R*t['size']).var()/len(t))/t['size'].mean()**2)
d=r['free_delivery'][0]-r['control'][0];se=np.sqrt(r['free_delivery'][1]+r['control'][1]);print('aov',r,d,d-1.96*se,d+1.96*se,2*stats.norm.sf(abs(d/se)))
for w in range(9,17):
    k=N[N.week==w].groupby('customer_id').size(); v=a.customer_id.map(k).fillna(0)
    t=test(v[a.grp=='free_delivery'],v[a.grp=='control']);print('wk',w-8,len(N[N.week==w]),np.round([t[2]/t[1],t[3]/t[1],t[4]/t[1]],3))
