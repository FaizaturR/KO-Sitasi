import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

st.set_page_config(page_title="Biblio-Graph", page_icon="🕸️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#F5F7FB}
.block-container{padding-top:1.6rem;max-width:1450px}
[data-testid="stSidebar"]{background:#111C3A}
[data-testid="stSidebar"] *{color:#E8EEFF!important}
.hero{background:linear-gradient(115deg,#172554,#263D80,#4169E1);padding:28px 32px;border-radius:20px;color:white;margin-bottom:20px}
.hero small{color:#C5D5FF;font-weight:700;letter-spacing:1.5px}
.hero h1{color:white;font-size:30px;margin:8px 0}
.hero p{color:#E1E9FF;margin:0}
.metric{background:white;border:1px solid #E5EAF2;border-radius:15px;padding:17px 19px;min-height:112px}
.mlabel{color:#64748B;font-size:12px;font-weight:600}
.mvalue{color:#172554;font-size:27px;font-weight:800;margin-top:8px}
.mnote{color:#94A3B8;font-size:11px}
.panel{background:white;border:1px solid #E5EAF2;border-radius:16px;padding:17px 19px}
.note{background:#FFF8E7;border:1px solid #FDE7B0;color:#8A5A00;padding:12px 15px;border-radius:12px;font-size:12px;margin:12px 0 18px}
</style>
""", unsafe_allow_html=True)

# Preview data only. Replace with verified research data before analysis.
articles = [
"IndoBERT for Indonesian Sentiment Analysis","Deep Learning on Indonesian Social Media",
"Transformer-Based Sentiment Classification","Sentiment Analysis of App Reviews",
"BERT Model for Public Opinion Mining","CNN-LSTM for Indonesian Text",
"Aspect-Based Sentiment Analysis","Comparative Study of LSTM and BERT",
"Indonesian Tweet Sentiment Classification","Fine-Tuning IndoBERT for Reviews",
"Neural Networks for Opinion Mining","Sentiment Classification in E-Commerce"
]
refs = [
"BERT: Pre-training of Deep Bidirectional Transformers","Attention Is All You Need",
"Deep Learning","IndoNLU: Benchmark and Resources","A Survey on Sentiment Analysis",
"Indonesian Text Classification","Recurrent Neural Networks","Convolutional Neural Networks",
"Pre-trained Language Models","Opinion Mining and Sentiment Analysis",
"Natural Language Processing","Transfer Learning for NLP"
]
bc = [(0,1,5),(0,2,4),(0,3,3),(1,2,4),(1,4,3),(2,3,5),(2,5,2),(3,4,4),(3,6,3),(4,5,3),(4,7,2),(5,6,4),(5,8,3),(6,7,4),(6,9,3),(7,8,3),(7,10,2),(8,9,4),(9,10,3),(10,11,2),(0,11,2)]
cc = [(0,1,8),(0,2,6),(0,3,4),(1,2,7),(1,4,5),(2,3,5),(2,5,4),(3,4,6),(3,6,3),(4,5,5),(4,7,4),(5,6,6),(5,8,3),(6,7,5),(6,9,4),(7,8,4),(7,10,3),(8,9,5),(9,10,4),(10,11,3),(0,11,3)]

def metric(label, value, note, icon):
    st.markdown(f'<div class="metric"><div class="mlabel">{icon} &nbsp;{label}</div><div class="mvalue">{value}</div><div class="mnote">{note}</div></div>', unsafe_allow_html=True)

def network(labels, edges, threshold, color):
    g = nx.Graph()
    g.add_nodes_from(range(len(labels)))
    for a,b,w in edges:
        if w >= threshold: g.add_edge(a,b,weight=w)
    pos = nx.spring_layout(g, seed=17, weight="weight", k=.8)
    ex,ey=[],[]
    for a,b in g.edges:
        ex += [pos[a][0],pos[b][0],None]
        ey += [pos[a][1],pos[b][1],None]
    edge = go.Scatter(x=ex,y=ey,mode="lines",line=dict(width=1.2,color="#CBD5E1"),hoverinfo="none")
    ns=list(g.nodes)
    node=go.Scatter(x=[pos[n][0] for n in ns],y=[pos[n][1] for n in ns],
        mode="markers+text",text=[str(n+1) for n in ns],textposition="top center",
        customdata=[labels[n] for n in ns],hovertemplate="<b>%{customdata}</b><extra></extra>",
        marker=dict(size=[14+g.degree(n)*3 for n in ns],color=color,line=dict(width=1.5,color="white")))
    fig=go.Figure([edge,node])
    fig.update_layout(height=490,margin=dict(l=5,r=5,t=5,b=5),paper_bgcolor="white",
        plot_bgcolor="white",showlegend=False,xaxis_visible=False,yaxis_visible=False)
    return fig,g

with st.sidebar:
    st.markdown("## 🕸️ BIBLIO-GRAPH")
    st.caption("Research network explorer")
    st.markdown("---")
    page=st.radio("NAVIGASI",["Dashboard","Bibliographic Coupling","Co-Citation","Tentang Aplikasi"])
    st.markdown("---")
    st.markdown("**TOPIK PENELITIAN**")
    st.caption("Analisis Sentimen pada Teks Berbahasa Indonesia Menggunakan Deep Learning dan Transformer")
    st.markdown("---")
    st.caption("MODE PREVIEW · DATA ILUSTRASI")

st.markdown("""
<div class="hero"><small>BIBLIOMETRIC NETWORK ANALYSIS</small>
<h1>Analisis Bibliometrik Berbasis Graf</h1>
<p>Eksplorasi hubungan antarartikel dan referensi ilmiah melalui pendekatan jaringan bibliometrik.</p></div>
""",unsafe_allow_html=True)
st.markdown('<div class="note">ⓘ <b>Mode preview:</b> angka, tabel, dan graf di halaman ini adalah data ilustrasi untuk menampilkan desain. Belum merupakan hasil penelitian.</div>',unsafe_allow_html=True)

if page=="Dashboard":
    st.markdown("### Ringkasan penelitian")
    st.caption("Gambaran umum dataset dan jaringan bibliometrik.")
    c=st.columns(4)
    for col,args in zip(c,[("Total Artikel","32","Artikel terindeks","📄"),("Total Penulis","86","Penulis teridentifikasi","✍️"),("Total Referensi","1.248","Rekaman referensi","📚"),("Tahun Publikasi","2020–2026","Rentang tahun","📅")]):
        with col: metric(*args)
    st.write("")
    left,right=st.columns([1.4,1])
    with left:
        st.markdown('<div class="panel">**Distribusi artikel per tahun**</div>',unsafe_allow_html=True)
        fig=go.Figure(go.Bar(x=[2020,2021,2022,2023,2024,2025,2026],y=[2,0,1,4,2,12,11],marker_color="#4169E1"))
        fig.update_layout(height=300,margin=dict(l=10,r=10,t=20,b=10),paper_bgcolor="white",plot_bgcolor="white",yaxis_title="Jumlah artikel")
        fig.update_yaxes(gridcolor="#EEF2F7")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown('<div class="panel">**Komposisi jenis dokumen**</div>',unsafe_allow_html=True)
        fig=go.Figure(go.Pie(labels=["Article","Conference Paper"],values=[17,15],hole=.68,marker_colors=["#4169E1","#06B6D4"]))
        fig.update_layout(height=300,margin=dict(l=5,r=5,t=20,b=5),paper_bgcolor="white",showlegend=True)
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Eksplorasi jaringan")
    a,b=st.columns(2)
    with a:
        st.markdown('<div class="panel"><h3>🔗 Bibliographic Coupling</h3><p>Menghubungkan artikel berdasarkan kesamaan referensi yang digunakan.</p></div>',unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel"><h3>📖 Co-Citation</h3><p>Menghubungkan referensi yang sering dikutip secara bersamaan.</p></div>',unsafe_allow_html=True)

elif page=="Bibliographic Coupling":
    st.markdown("### 🔗 Bibliographic Coupling")
    st.caption("Jaringan keterkaitan antarartikel berdasarkan referensi yang sama.")
    c=st.columns(3)
    for col,args in zip(c,[("Artikel dalam jaringan","12","Node artikel","📄"),("Hubungan terbentuk","21","Edge sebelum filter","🔗"),("Kekuatan maksimum","5","Shared references","⚡")]):
        with col: metric(*args)
    st.write("")
    threshold=st.slider("Minimum kekuatan hubungan",1,5,2,key="bc")
    st.caption("Semakin tinggi threshold, semakin sedikit hubungan yang ditampilkan.")
    fig,g=network(articles,bc,threshold,"#4169E1")
    st.markdown('<div class="panel">**Visualisasi jaringan artikel**</div>',unsafe_allow_html=True)
    st.plotly_chart(fig,use_container_width=True)
    st.caption(f"Graf menampilkan {g.number_of_nodes()} node dan {g.number_of_edges()} edge.")
    df=pd.DataFrame([{"Artikel 1":articles[a],"Artikel 2":articles[b],"Kekuatan Coupling":w} for a,b,w in bc if w>=threshold]).sort_values("Kekuatan Coupling",ascending=False)
    st.markdown("#### Pasangan artikel dengan hubungan terkuat")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("⬇️ Unduh tabel CSV",df.to_csv(index=False).encode("utf-8-sig"),"bibliographic_coupling_preview.csv","text/csv")

elif page=="Co-Citation":
    st.markdown("### 📖 Co-Citation")
    st.caption("Jaringan referensi yang dikutip secara bersamaan oleh artikel penelitian.")
    c=st.columns(3)
    for col,args in zip(c,[("Referensi dalam jaringan","12","Node referensi","📚"),("Hubungan co-citation","21","Edge sebelum filter","🔗"),("Frekuensi maksimum","8","Co-citation frequency","⚡")]):
        with col: metric(*args)
    st.write("")
    threshold=st.slider("Minimum frekuensi co-citation",1,8,3,key="cc")
    st.caption("Atur nilai minimum agar jaringan lebih fokus pada referensi yang sering dikutip bersama.")
    fig,g=network(refs,cc,threshold,"#8B5CF6")
    st.markdown('<div class="panel">**Visualisasi jaringan referensi**</div>',unsafe_allow_html=True)
    st.plotly_chart(fig,use_container_width=True)
    st.caption(f"Graf menampilkan {g.number_of_nodes()} node dan {g.number_of_edges()} edge.")
    df=pd.DataFrame([{"Referensi 1":refs[a],"Referensi 2":refs[b],"Frekuensi Co-Citation":w} for a,b,w in cc if w>=threshold]).sort_values("Frekuensi Co-Citation",ascending=False)
    st.markdown("#### Pasangan referensi dengan frekuensi tertinggi")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("⬇️ Unduh tabel CSV",df.to_csv(index=False).encode("utf-8-sig"),"co_citation_preview.csv","text/csv")

else:
    st.markdown("### Tentang aplikasi")
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.markdown("**Analisis Bibliometrik Berbasis Graf**")
    st.write("Aplikasi ini dirancang untuk mengeksplorasi struktur hubungan dalam kumpulan publikasi ilmiah menggunakan pendekatan analisis jaringan bibliometrik.")
    st.markdown("**Metode yang digunakan**")
    st.write("- Bibliographic Coupling: menghubungkan dua artikel apabila keduanya memiliki referensi yang sama.")
    st.write("- Co-Citation: menghubungkan dua referensi apabila keduanya dikutip bersama oleh artikel lain.")
    st.write("**Teknologi:** Python · Streamlit · NetworkX · Plotly · Pandas")
    st.markdown('</div>',unsafe_allow_html=True)

st.markdown("---")
st.caption("BIBLIO-GRAPH · Prototype antarmuka aplikasi analisis bibliometrik")
