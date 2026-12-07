import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

st.set_page_config(page_title='Analisis Referensi & Kositasi',page_icon='📚',layout='wide')

# DATA DEMO: ganti dengan data penelitian yang sudah tervalidasi.
P=[
('P01','IndoBERT for Indonesian Sentiment Analysis','Author A et al.',2023,28),
('P02','Deep Learning on Indonesian Social Media','Author B et al.',2024,31),
('P03','Transformer-Based Sentiment Classification','Author C et al.',2025,35),
('P04','Sentiment Analysis of App Reviews','Author D et al.',2025,24),
('P05','BERT Model for Public Opinion Mining','Author E et al.',2025,29),
('P06','CNN-LSTM for Indonesian Text','Author F et al.',2026,33),
('P07','Aspect-Based Sentiment Analysis','Author G et al.',2026,30),
('P08','Comparative Study of LSTM and BERT','Author H et al.',2026,27)]
R=[('R01','BERT: Pre-training of Deep Bidirectional Transformers','Devlin et al.'),('R02','Attention Is All You Need','Vaswani et al.'),('R03','Deep Learning','Goodfellow et al.'),('R04','IndoNLU: Benchmark and Resources','Wilie et al.'),('R05','A Survey on Sentiment Analysis','Liu et al.'),('R06','Indonesian Text Classification','Zhang et al.'),('R07','Recurrent Neural Networks','Hochreiter & Schmidhuber'),('R08','Convolutional Neural Networks','LeCun et al.'),('R09','Pre-trained Language Models','Peters et al.'),('R10','Opinion Mining and Sentiment Analysis','Pang & Lee'),('R11','Natural Language Processing','Jurafsky & Martin'),('R12','Transfer Learning for NLP','Pan & Yang')]
CO=[(0,1,8),(0,2,6),(0,3,4),(1,2,7),(1,4,5),(2,3,5),(2,5,4),(3,4,6),(3,6,3),(4,5,5),(4,7,4),(5,6,6),(5,8,3),(6,7,5),(6,9,4),(7,8,4),(7,10,3),(8,9,5),(9,10,4),(10,11,3),(0,11,3)]
BC=[(0,1,5),(0,2,4),(0,3,3),(1,2,4),(1,4,3),(2,3,5),(2,5,2),(3,4,4),(3,6,3),(4,5,3),(4,7,2),(5,6,4),(5,7,3),(6,7,4),(0,7,2)]

if 'dark' not in st.session_state: st.session_state.dark=False
dark=st.session_state.dark
bg='#111111' if dark else '#f6f6f4'; card='#191919' if dark else '#fff'; fg='#efefef' if dark else '#191919'; muted='#9c9c9c' if dark else '#666'; border='#2e2e2e' if dark else '#e2e2de'; grid='#262626' if dark else '#ececea'
st.markdown(f'''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html,body,[class*="css"]{{font-family:Inter,system-ui,sans-serif}} .stApp{{background:{bg};color:{fg}}}
.block-container{{max-width:1680px;padding:1.25rem 1.6rem 2.5rem}}
h1{{font-size:20px!important;font-weight:650!important;margin-bottom:3px!important}}
h2{{font-size:15px!important}} h3{{font-size:14px!important}}
[data-testid="stMetric"]{{background:{card};border:1px solid {border};border-radius:10px;padding:12px 14px;min-height:88px}}
[data-testid="stMetricLabel"]{{font-size:12px;color:{muted}!important}} [data-testid="stMetricValue"]{{font-size:26px;color:{fg}!important}}
div[data-testid="stPlotlyChart"],div[data-testid="stDataFrame"]{{background:{card};border:1px solid {border};border-radius:10px;padding:8px}}
div[data-testid="stTabs"]{{border-bottom:1px solid {border}}} div[data-testid="stTabs"] button{{font-size:13px;padding:9px 12px;color:{muted}}}
div[data-testid="stTabs"] button[aria-selected="true"]{{color:{fg};border-bottom:2px solid #257de0}}
div[data-testid="stSidebar"]{{background:{card};border-right:1px solid {border}}}
.panel{{background:{card};border:1px solid {border};border-radius:10px;padding:14px 16px;margin-bottom:12px}}
.note{{font-size:12px;color:{muted};margin-top:-6px;margin-bottom:12px}}
.preview{{background:{'#332a17' if dark else '#fff8e7'};border:1px solid {'#66512b' if dark else '#f1dfb5'};color:{'#f0cc80' if dark else '#805b14'};border-radius:8px;padding:9px 12px;font-size:12px;margin:12px 0 16px}}
hr{{border-color:{border}}}
</style>''',unsafe_allow_html=True)

h1,h2=st.columns([8,1])
with h1:
 st.markdown('# Analisis Referensi, Jaringan Sitasi & Kositasi')
 st.markdown(f'<div style="font-size:13px;color:{muted};margin-top:-5px">Eksplorasi daftar referensi, hubungan sitasi, bibliographic coupling, dan co-citation.</div>',unsafe_allow_html=True)
with h2:
 st.write('')
 if st.button('☀️ / 🌙 Tema'): st.session_state.dark=not st.session_state.dark; st.rerun()
st.markdown('<div class="preview">MODE PREVIEW — Angka, tabel, dan graf masih data ilustrasi untuk menampilkan desain, bukan hasil penelitian.</div>',unsafe_allow_html=True)

def layout(fig,height=420):
 fig.update_layout(height=height,margin=dict(l=8,r=8,t=10,b=8),paper_bgcolor=card,plot_bgcolor=card,font=dict(color=fg,size=11),xaxis=dict(gridcolor=grid),yaxis=dict(gridcolor=grid))
 return fig
def bars(labels,vals,color='#257de0'):
 f=go.Figure(go.Bar(x=vals,y=labels,orientation='h',marker_color=color)); f.update_layout(yaxis=dict(autorange='reversed'),showlegend=False); return layout(f,max(280,26*len(labels)))
def graph(labels,edges,threshold,color):
 G=nx.Graph();G.add_nodes_from(range(len(labels)));G.add_weighted_edges_from([(a,b,w) for a,b,w in edges if w>=threshold])
 if not G.edges: return go.Figure(),G
 pos=nx.spring_layout(G,seed=22,weight='weight',iterations=100)
 ex=[];ey=[]
 for a,b in G.edges: ex += [pos[a][0],pos[b][0],None];ey += [pos[a][1],pos[b][1],None]
 traces=[go.Scatter(x=ex,y=ey,mode='lines',line=dict(color='#888',width=1.3),hoverinfo='none')]
 for n in G.nodes:
  traces.append(go.Scatter(x=[pos[n][0]],y=[pos[n][1]],mode='markers+text',text=[labels[n][:22]],textposition='top center',hovertext=[labels[n]],hovertemplate='<b>%{hovertext}</b><extra></extra>',marker=dict(size=16+G.degree(n)*3,color=color,line=dict(color=card,width=1.5)),textfont=dict(size=10,color=fg),showlegend=False))
 f=go.Figure(traces);f.update_layout(showlegend=False,xaxis_visible=False,yaxis_visible=False,dragmode='pan');return layout(f,590),G
def table(df,name):
 st.dataframe(df,use_container_width=True,hide_index=True,height=min(500,55+len(df)*36))
 st.download_button('Unduh CSV',df.to_csv(index=False).encode('utf-8-sig'),name+'.csv','text/csv',key='download_'+name)

tabs=st.tabs(['Ringkasan kositasi','Peta kositasi','Jaringan sitasi','Kopling bibliografis','Tabel'])
with tabs[0]:
 metrics=[('8 / 8','paper dengan daftar referensi'),('237','total sitasi keluar'),('96','referensi unik'),('42','referensi dikutip ≥ 2×'),('128','pasangan kositasi'),('5','sitasi antar paper korpus')]
 cols=st.columns(6)
 for c,(v,l) in zip(cols,metrics): c.metric(l,v)
 a,b=st.columns(2)
 with a:
  st.markdown('<div class="panel"><b>Referensi paling sering dikutip oleh korpus</b><div class="note">Jumlah paper hasil kueri yang mengutip referensi tersebut (20 teratas)</div></div>',unsafe_allow_html=True)
  st.plotly_chart(bars([r[2] for r in R[:8]],[8,7,6,5,5,4,4,3]),use_container_width=True)
 with b:
  top=sorted(CO,key=lambda x:x[2],reverse=True)[:8]
  st.markdown('<div class="panel"><b>Pasangan referensi yang paling sering dikutip bersama</b><div class="note">Jumlah paper yang mengutip kedua referensi sekaligus</div></div>',unsafe_allow_html=True)
  st.plotly_chart(bars([R[x][2]+' + '+R[y][2] for x,y,w in top],[w for x,y,w in top],'#f47230'),use_container_width=True)
 st.markdown('### Matriks kositasi — 12 referensi teratas')
 m=[[0]*len(R) for _ in R]
 for i,v in enumerate([8,7,6,5,5,4,4,3,3,3,2,2]):m[i][i]=v
 for x,y,w in CO:m[x][y]=m[y][x]=w
 st.dataframe(pd.DataFrame(m,index=[r[0] for r in R],columns=[r[0] for r in R]),use_container_width=True)
 st.markdown('### Klaster kositasi (contoh)')
 c1,c2,c3=st.columns(3)
 for c,title,desc,col in [(c1,'Klaster 1','BERT · Transformer · IndoNLU','#257de0'),(c2,'Klaster 2','Deep Learning · CNN · RNN','#f47230'),(c3,'Klaster 3','Sentiment Analysis · Opinion Mining · NLP','#00b894')]:
  c.markdown(f'<div class="panel"><b><span style="color:{col}">●</span> {title}</b><div class="note">{desc}</div></div>',unsafe_allow_html=True)
with tabs[1]:
 x,y,z=st.columns([1,1,3]); cut=x.slider('Kositasi minimum',1,8,2); labels=y.checkbox('Tampilkan label',True); search=z.text_input('Cari penulis / judul referensi',placeholder='Ketik kata kunci…')
 f,G=graph([r[1] for r in R],CO,cut,'#257de0');st.plotly_chart(f,use_container_width=True)
 st.caption(f'{G.number_of_nodes()} referensi · {G.number_of_edges()} hubungan setelah filter. Ukuran simpul menunjukkan keterhubungan; garis menunjukkan kekuatan kositasi.')
 df=pd.DataFrame([(R[a][1],R[b][1],w) for a,b,w in CO if w>=cut],columns=['Referensi A','Referensi B','Frekuensi kositasi'])
 if search:df=df[df.astype(str).apply(lambda s:s.str.contains(search,case=False)).any(axis=1)]
 st.markdown('#### Pasangan referensi yang lolos filter');table(df.sort_values('Frekuensi kositasi',ascending=False),'pasangan_kositasi')
with tabs[2]:
 direct=st.checkbox('Hanya sitasi antar paper korpus',False);search=st.text_input('Cari judul / penulis paper',placeholder='Ketik kata kunci…')
 edges=[(i,8+(i%8),1) for i in range(8)]+[(i,8+((i+1)%8),1) for i in range(8)]
 if not direct:edges += [(0,1,2),(2,0,1),(3,2,1),(4,1,1)]
 labels=[p[0]+' · '+p[1] for p in P]+[r[0]+' · '+r[1] for r in R[:8]]
 f,G=graph(labels,edges,1,'#257de0');st.plotly_chart(f,use_container_width=True)
 st.caption('Arah hubungan: paper pengutip → paper/referensi yang dikutip. Biru: paper korpus; oranye: referensi.')
 df=pd.DataFrame(P,columns=['ID','Judul','Penulis','Tahun','Jumlah referensi'])
 if search:df=df[df.astype(str).apply(lambda s:s.str.contains(search,case=False)).any(axis=1)]
 st.markdown('#### Paper dalam korpus');table(df,'daftar_paper')
with tabs[3]:
 x,y,z=st.columns([1,1,3]);cut=x.slider('Referensi bersama minimum',1,5,2);labels=y.checkbox('Tampilkan label',False);search=z.text_input('Cari judul / penulis paper',placeholder='Ketik kata kunci…')
 f,G=graph([p[0]+' · '+p[1] for p in P],BC,cut,'#00b894');st.plotly_chart(f,use_container_width=True)
 st.caption(f'{G.number_of_nodes()} paper · {G.number_of_edges()} hubungan setelah filter. Dua paper terhubung jika menggunakan referensi yang sama.')
 df=pd.DataFrame([(P[a][0]+' — '+P[a][1],P[b][0]+' — '+P[b][1],w) for a,b,w in BC if w>=cut],columns=['Artikel A','Artikel B','Referensi bersama'])
 if search:df=df[df.astype(str).apply(lambda s:s.str.contains(search,case=False)).any(axis=1)]
 table(df.sort_values('Referensi bersama',ascending=False),'kopling_bibliografis')
with tabs[4]:
 st.markdown('### Pasangan kositasi')
 df=pd.DataFrame([(R[a][0],R[a][1],R[b][0],R[b][1],w) for a,b,w in sorted(CO,key=lambda x:x[2],reverse=True)],columns=['ID Referensi A','Referensi A','ID Referensi B','Referensi B','Kositasi'])
 q=st.text_input('Saring pasangan referensi',key='q_pair')
 if q:df=df[df.astype(str).apply(lambda s:s.str.contains(q,case=False)).any(axis=1)]
 table(df,'tabel_pasangan_kositasi')
 st.markdown('### Paper korpus (hasil kueri)')
 df=pd.DataFrame(P,columns=['ID','Judul','Penulis','Tahun','Jumlah referensi']);q=st.text_input('Saring paper',key='q_paper')
 if q:df=df[df.astype(str).apply(lambda s:s.str.contains(q,case=False)).any(axis=1)]
 table(df,'tabel_paper')
st.divider();st.caption('Analisis Referensi, Jaringan Sitasi & Kositasi · Prototype Streamlit')
