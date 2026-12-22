import streamlit as st, pandas as pd, plotly.express as px
st.set_page_config(page_title="Zippto Night Owl",layout="wide")
load=st.cache_data(lambda: pd.read_parquet('dashboard_data.parquet'))
d=load()
st.title("Zippto Night Owl: unit economics")
for col,label in [('city','City'),('band','Hour band (IST)'),('week','Week'),('grp','Experiment group')]:
    s=st.sidebar.multiselect(label,sorted(d[col].unique()))
    if s: d=d[d[col].isin(s)]
if d.empty: st.warning("No orders match these filters."); st.stop()
rep=(d.groupby('customer_id').size()>=2).mean()
for c,(k,v) in zip(st.columns(6),[("Orders",f"{len(d):,}"),("GMV",f"₹{d.gmv.sum()/1e7:.2f} cr"),("AOV",f"₹{d.gmv.mean():.0f}"),("Margin/order",f"₹{d.margin.mean():.2f}"),("Repeat rate",f"{rep:.1%}"),("On-time",f"{d.on_time.mean():.1%}")]): c.metric(k,v)
agg=dict(orders=('order_id','size'),gmv=('gmv','sum'),aov=('gmv','mean'),margin=('margin','mean'),on_time=('on_time','mean'))
by=st.selectbox("Break down by",['week','city','band','grp','store_id','hr'])
t=d.groupby(by).agg(**agg).reset_index()
m=st.selectbox("Metric",list(agg))
st.plotly_chart(px.line(t,x=by,y=m,markers=True) if by in ('week','hr') else px.bar(t,x=by,y=m))
st.dataframe(t,hide_index=True)
st.subheader("Drill down")
v=st.selectbox(f"Pick one {by}",t[by])
x=d[d[by]==v]
st.dataframe(x.groupby(['city','store_id','band']).agg(**agg).reset_index(),hide_index=True)
st.caption("Night store cost is spread over each city-week's night orders.")
