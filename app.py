import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
st.set_page_config(page_title='SupplyChain IQ',page_icon='📦',layout='wide')
st.markdown('''<style>.stApp{background:#091321;color:#e7f2ef}[data-testid="stSidebar"]{background:#101f30}[data-testid="stMetric"]{background:#14283a;border:1px solid #294356;border-radius:16px;padding:20px;border-top:3px solid #34d399}[data-testid="stMetricValue"]{color:#6ee7b7}.block-container{padding-top:2rem;max-width:1500px}h1,h2,h3{letter-spacing:-.035em}.hero{background:linear-gradient(110deg,#123d39,#142438);padding:28px;border-radius:20px;border:1px solid #286052;margin-bottom:24px}.eyebrow{color:#6ee7b7;font-size:12px;letter-spacing:3px;font-weight:700}</style>''',unsafe_allow_html=True)
st.sidebar.title('◈ SupplyChain IQ')
st.sidebar.caption('OPERATIONS INTELLIGENCE / DAY 14')
page=st.sidebar.radio('WORKSPACE',['Executive overview','Product intelligence','Delivery intelligence','Data explorer'])
st.markdown(f'<div class="hero"><div class="eyebrow">SUPPLY CHAIN / INTELLIGENCE WORKSPACE</div><h1>{page}</h1><p>Turn operational data into confident business decisions.</p></div>',unsafe_allow_html=True)
@st.cache_data
def load(p):
    return pd.read_csv(p,encoding='latin1',low_memory=False)
p=Path('DataCoSupplyChainDataset.csv')
if not p.exists():
    st.info('Upload the original DataCoSupplyChainDataset.csv to activate the workspace. No sample metrics are generated.')
    u=st.file_uploader('DataCo dataset',type=['csv'])
    if u is None: st.stop()
    p.write_bytes(u.getvalue())
d=load(str(p))
required=['Order Item Quantity','Sales','Product Name','Late_delivery_risk','order date (DateOrders)','Order Region','Shipping Mode','Order Id']
missing=set(required)-set(d.columns)
if missing: st.error(f'Missing dataset columns: {sorted(missing)}'); st.stop()
d['date']=pd.to_datetime(d['order date (DateOrders)'],errors='coerce'); d['month']=d.date.dt.to_period('M').astype(str)
regions=st.sidebar.multiselect('Regions',sorted(d['Order Region'].dropna().unique()),default=[])
if regions: d=d[d['Order Region'].isin(regions)]
if d.empty: st.warning('No matching records'); st.stop()
a,b,c,e=st.columns(4); a.metric('Reported sales',f"${d.Sales.sum():,.0f}"); b.metric('Orders',f"{d['Order Id'].nunique():,}"); c.metric('Units ordered',f"{d['Order Item Quantity'].sum():,}"); e.metric('Late delivery line rate',f"{d.Late_delivery_risk.mean():.1%}")
def chart(fig):
    fig.update_layout(template='plotly_dark',paper_bgcolor='#142438',plot_bgcolor='#142438',margin=dict(l=25,r=25,t=55,b=25),font=dict(color='#dcece9'),colorway=['#34d399','#60a5fa','#fbbf24','#a78bfa']); st.plotly_chart(fig,use_container_width=True)
if page=='Executive overview':
    l,r=st.columns([3,2]);
    with l: chart(px.area(d.groupby('month',as_index=False).Sales.sum(),x='month',y='Sales',title='Monthly reported sales'))
    with r: chart(px.bar(d.groupby('Order Region',as_index=False).Sales.sum().nlargest(10,'Sales'),x='Sales',y='Order Region',orientation='h',title='Leading markets'))
    chart(px.bar(d.groupby('Product Name',as_index=False)['Order Item Quantity'].sum().nlargest(12,'Order Item Quantity'),x='Order Item Quantity',y='Product Name',orientation='h',title='Top product demand'))
elif page=='Product intelligence':
    g=d.groupby('Product Name',as_index=False).agg(units=('Order Item Quantity','sum'),sales=('Sales','sum')).sort_values('sales',ascending=False); g['cumulative_share']=g.sales.cumsum()/g.sales.sum(); g['ABC']=pd.cut(g.cumulative_share,[-float('inf'),.8,.95,float('inf')],labels=['A','B','C']); chart(px.scatter(g,x='units',y='sales',color='ABC',hover_name='Product Name',title='Product portfolio / ABC analysis')); st.dataframe(g,use_container_width=True)
elif page=='Delivery intelligence':
    g=d.groupby('Shipping Mode',as_index=False).Late_delivery_risk.mean(); chart(px.bar(g,x='Shipping Mode',y='Late_delivery_risk',title='Late delivery line rate by shipping mode')); st.caption('Shipping performance, not supplier performance.')
else:
    cols=[c for c in required if c!='Order Id']; st.dataframe(d[cols],use_container_width=True); st.download_button('Export filtered analytics',d[cols].to_csv(index=False),'analytics.csv')
st.caption('DataCo historical order records • No actual warehouse stock or supplier inventory inferred.')
