import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

st.set_page_config(page_title="Analisis Referensi & Jaringan Sitasi", page_icon="📚", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:Inter,system-ui,sans-serif}
.stApp{background:#f6f6f4;color:#191919}.block-container{padding:1.2rem 1.5rem 2.5rem;max-width:1600px}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e2e2de}
[data-testid="stMetric"]{background:#fff;border:1px solid #e2e2de;border-radius:10px;padding:12px 14px}
[data-testid="stMetricLabel"]{font-size:12px;color:#666}[data-testid="stMetricValue"]{font-size:24px}
div[data-testid="stPlotlyChart"],div[data-testid="stDataFrame"]{background:#fff;border:1px solid #e2e2de;border-radius:10px;padding:7px}
.card{background:#fff;border:1px solid #e2e2de;border-radius:10px;padding:14px 16px;margin-bottom:12px}
.muted{color:#666;font-size:12px}.preview{background:#fff8e7;border:1px solid #f1dfb5;color:#805b14;border-radius:8px;padding:9px 12px;font-size:12px;margin:12px 0 16px}
div[data-testid="stTabs"] button{font-size:13px;font-weight:600}
</style>
""",unsafe_allow_html=True)

# DATA ILUSTRASI UNTUK PREVIEW UI, BUKAN HASIL PENELITIAN
papers=[
("P01","IndoBERT for Indonesian Sentiment Analysis","Author A et al.",2023,28),
("P02","Deep Learning on Indonesian Social Media","Author B et al.",2024,31),
("P03","Transformer-Based Sentiment Classification","Author C et al.",2025,35),
("P04","Sentiment Analysis of App Reviews","Author D et al.",2025,24),
("P05","BERT Model for Public Opinion Mining","Author E et al.",2025,29),
("P06","CNN-LSTM for Indonesian Text","Author F et al.",2026,33),
("P07","Aspect-Based Sentiment Analysis","Author G et al.",2026,30),
("P08","Comparative Study of LSTM and BERT","Author H et al.",2026,27)]
refs=["BERT: Pre-training of Deep Bidirectional Transformers","Attention Is All You Need","Deep Learning","IndoNLU: Benchmark and Resources","A Survey on Sentiment Analysis","Indonesian Text Classification","Recurrent Neural Networks","Convolutional Neural Networks","Pre-trained Language Models","Opinion Mining and Sentiment Analysis","Natural Language Processing","Transfer Learning for NLP"]
authors=["Devlin et al.","Vaswani et al.","Goodfellow et al.","Wilie et al.","Liu et al.","Zhang et al.","Hochreiter & Schmidhuber","LeCun et al.","Peters et al.","Pang & Lee","Jurafsky & Martin","Pan & Yang"]
co=[(0,1,8),(0,2,6),(0,3,4),(1,2,7),(1,4,5),(2,3,5),(2,5,4),(3,4,6),(3,6,3),(4,5,5),(4,7,4),(5,6,6),(5,8,3),(6,7,5),(6,9,4),(7,8,4),(7,10,3),(8,9,5),(9,10,4),(10,11,3),(0,11,3)]
bc=[(0,1,5),(0,2,4),(0,3,3),(1,2,4),(1,4,3),(2,3,5),(2,5,2),(3,4,4),(3,6,3),(4,5,3),(4,7,2),(5,6,4),(5,7,3),(6,7,4),(0,7,2)]

def graph(labels,edges,cut,color):
    g=nx.Graph();g.add_nodes_from(range(len(labels)))
    g.add_weighted_edges_from([(a,b,w) for a,b,w in edges if w>=cut])
    pos=nx.spring_layout(g,seed=22,k=.9,weight="weight",iterations=80)
    x=[];y=[]
    for a,b in g.edges:x += [pos[a][0],pos[b][0],None];y += [pos[a][1],pos[b][1],None]
    e=go.Scatter(x=x,y=y,mode="lines",line=dict(color="#bdbdb8",width=1.2),hoverinfo="none")
    ns=list(g.nodes)
    n=go.Scatter(x=[pos[i][0] for i in ns],y=[pos[i][1] for i in ns],mode="markers+text",
        text=[str(i+1) for i in ns],textposition="top center",customdata=[labels[i] for i in ns],
        hovertemplate="<b>%{customdata}</b><extra></extra>",
        marker=dict(size=[15+g.degree(i)*3 for i in ns],color=color,line=dict(color="white",width=1.5)),
        textfont=dict(size=10,color="#555"))
    f=go.Figure([e,n]);f.update_layout(height=570,margin=dict(l=5,r=5,t=5,b=5),paper_bgcolor="white",plot_bgcolor="white",showlegend=False,xaxis_visible=False,yaxis_visible=False)
    return f,g

def bars(labels,values,color):
    f=go.Figure(go.Bar(x=values,y=labels,orientation="h",marker_color=color))
    f.update_layout(height=max(280,len(labels)*28),margin=dict(l=8,r=8,t=5,b=5),paper_bgcolor="white",plot_bgcolor="white",yaxis=dict(autorange="reversed"),font=dict(size=11,color="#555"))
    f.update_xaxes(gridcolor="#ececea")
    return f

st.markdown("## Analisis Referensi, Jaringan Sitasi & Kositasi")
st.markdown('<div class="muted">Eksplorasi daftar referensi, hubungan sitasi, bibliographic coupling, dan co-citation.</div>',unsafe_allow_html=True)
st.markdown('<div class="preview">MODE PREVIEW — Seluruh angka, tabel, dan graf masih data ilustrasi untuk melihat desain, bukan hasil penelitian.</div>',unsafe_allow_html=True)
with st.sidebar:
    st.markdown("### 📚 Navigasi analisis")
    page=st.radio("ANALISIS",["Ringkasan kositasi","Peta kositasi","Jaringan sitasi","Kopling bibliografis","Tabel"],label_visibility="collapsed")
    st.divider();st.markdown("**Topik penelitian**")
    st.caption("Analisis Sentimen pada Teks Berbahasa Indonesia Menggunakan Deep Learning dan Transformer")
    st.divider();st.caption("Prototype antarmuka · data ilustrasi")

if page=="Ringkasan kositasi":
    cols=st.columns(6)
    for c,(v,l) in zip(cols,[("8 / 8","paper dengan referensi"),("237","total sitasi keluar"),("96","referensi unik"),("42","referensi dikutip ≥ 2×"),("128","pasangan kositasi"),("5","sitasi antar paper")]):c.metric(l,v)
    a,b=st.columns(2)
    with a:
        st.markdown('<div class="card"><b>Referensi paling sering dikutip oleh korpus</b><div class="muted">Jumlah paper hasil kueri yang mengutip referensi tersebut</div></div>',unsafe_allow_html=True)
        st.plotly_chart(bars(refs[:8],[8,7,6,5,5,4,4,3],"#257de0"),use_container_width=True)
    with b:
        st.markdown('<div class="card"><b>Pasangan referensi yang paling sering dikutip bersama</b><div class="muted">Jumlah paper yang mengutip kedua referensi sekaligus</div></div>',unsafe_allow_html=True)
        top=sorted(co,key=lambda x:x[2],reverse=True)[:8]
        st.plotly_chart(bars([f"{authors[x]} + {authors[y]}" for x,y,w in top],[w for x,y,w in top],"#f47230"),use_container_width=True)
    st.markdown("### Matriks kositasi — 12 referensi")
    mat=[[0]*12 for _ in range(12)]
    for i,v in enumerate([8,7,6,5,5,4,4,3,3,3,2,2]):mat[i][i]=v
    for x,y,w in co:mat[x][y]=mat[y][x]=w
    st.dataframe(pd.DataFrame(mat,index=[f"R{i+1}" for i in range(12)],columns=[f"R{i+1}" for i in range(12)]),use_container_width=True)
    st.markdown("### Klaster kositasi")
    st.markdown("- **Klaster 1:** BERT, Transformer, IndoNLU\n- **Klaster 2:** Deep Learning, CNN, RNN\n- **Klaster 3:** Sentiment Analysis, Opinion Mining, NLP")

elif page=="Peta kositasi":
    st.markdown("### Peta kositasi")
    st.caption("Setiap simpul adalah referensi; garis menunjukkan referensi yang dikutip bersama.")
    cut=st.slider("Kositasi minimum",1,8,2)
    fig,g=graph(refs,co,cut,"#257de0");st.plotly_chart(fig,use_container_width=True)
    st.caption(f"{g.number_of_nodes()} referensi · {g.number_of_edges()} hubungan setelah filter.")
    df=pd.DataFrame([(refs[x],refs[y],w) for x,y,w in co if w>=cut],columns=["Referensi A","Referensi B","Frekuensi kositasi"]).sort_values("Frekuensi kositasi",ascending=False)
    st.dataframe(df,use_container_width=True,hide_index=True)

elif page=="Jaringan sitasi":
    st.markdown("### Jaringan sitasi")
    st.caption("Relasi paper penelitian dengan referensi yang digunakan.")
    labels=[p[0]+" · "+p[1] for p in papers]+refs[:8]
    edges=[(i,8+(i%8),1) for i in range(8)]+[(i,8+((i+1)%8),1) for i in range(8)]
    fig,g=graph(labels,edges,1,"#257de0");st.plotly_chart(fig,use_container_width=True)
    st.markdown('<span class="pill">Biru: paper korpus</span> &nbsp; <span class="pill">Oranye: referensi</span>',unsafe_allow_html=True)
    st.caption("Relasi masih ilustrasi. Arah sitasi dan metadata lengkap akan dipasang dari data final.")

elif page=="Kopling bibliografis":
    st.markdown("### Kopling bibliografis")
    st.caption("Dua artikel terhubung apabila menggunakan referensi yang sama.")
    cut=st.slider("Referensi bersama minimum",1,5,2)
    labels=[p[0]+" · "+p[1] for p in papers]
    fig,g=graph(labels,bc,cut,"#00a888");st.plotly_chart(fig,use_container_width=True)
    st.caption(f"{g.number_of_nodes()} artikel · {g.number_of_edges()} hubungan setelah filter.")
    df=pd.DataFrame([(papers[x][1],papers[y][1],w) for x,y,w in bc if w>=cut],columns=["Artikel A","Artikel B","Referensi bersama"]).sort_values("Referensi bersama",ascending=False)
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("Unduh tabel CSV",df.to_csv(index=False).encode("utf-8-sig"),"kopling_preview.csv","text/csv")

else:
    st.markdown("### Tabel data")
    t1,t2=st.tabs(["Pasangan kositasi","Paper hasil kueri"])
    with t1:
        df=pd.DataFrame([(refs[x],refs[y],w) for x,y,w in sorted(co,key=lambda x:x[2],reverse=True)],columns=["Referensi A","Referensi B","Kositasi"])
        q=st.text_input("Cari pasangan referensi")
        if q:df=df[df.astype(str).apply(lambda c:c.str.contains(q,case=False)).any(axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Unduh CSV",df.to_csv(index=False).encode("utf-8-sig"),"pasangan_kositasi_preview.csv","text/csv")
    with t2:
        df=pd.DataFrame(papers,columns=["ID","Judul","Penulis","Tahun","Jumlah referensi"])
        q=st.text_input("Cari paper")
        if q:df=df[df.astype(str).apply(lambda c:c.str.contains(q,case=False)).any(axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Unduh CSV",df.to_csv(index=False).encode("utf-8-sig"),"paper_preview.csv","text/csv")

st.divider()
st.caption("Analisis Referensi & Jaringan Sitasi · Prototype antarmuka")
