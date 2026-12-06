import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import tempfile
from pathlib import Path

st.set_page_config(page_title="Analisis Ko-Sitasi", page_icon="🔗", layout="wide")

st.title("Analisis Ko-Sitasi")
st.caption("Visualisasi jaringan ko-sitasi untuk penelitian analisis sentimen Bahasa Indonesia.")

st.info(
    "Unggah file hasil analisis ko-sitasi dalam format CSV. "
    "Aplikasi ini mengharapkan kolom: Referensi 1, Referensi 2, dan Frekuensi Ko-sitasi."
)

uploaded = st.file_uploader("Unggah hubungan_kositasi.csv", type=["csv"])

if uploaded is None:
    st.warning("Silakan unggah CSV hasil analisis ko-sitasi untuk menampilkan jaringan.")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as e:
    st.error(f"CSV tidak dapat dibaca: {e}")
    st.stop()

required = ["Referensi 1", "Referensi 2", "Frekuensi Ko-sitasi"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error(
        "Kolom berikut belum ditemukan: " + ", ".join(missing) +
        ". Pastikan file merupakan hasil analisis ko-sitasi, bukan file daftar referensi mentah."
    )
    st.write("Kolom yang ditemukan:", df.columns.tolist())
    st.stop()

df = df[required].copy()
df["Referensi 1"] = df["Referensi 1"].fillna("").astype(str).str.strip()
df["Referensi 2"] = df["Referensi 2"].fillna("").astype(str).str.strip()
df["Frekuensi Ko-sitasi"] = pd.to_numeric(df["Frekuensi Ko-sitasi"], errors="coerce")
df = df.dropna(subset=["Frekuensi Ko-sitasi"])
df = df[
    (df["Referensi 1"] != "") &
    (df["Referensi 2"] != "") &
    (df["Referensi 1"] != df["Referensi 2"])
]

if df.empty:
    st.error("Tidak ada pasangan referensi yang valid pada file CSV.")
    st.stop()

max_weight = max(1, int(df["Frekuensi Ko-sitasi"].max()))
min_weight = int(df["Frekuensi Ko-sitasi"].min())
if min_weight < 1:
    df = df[df["Frekuensi Ko-sitasi"] >= 1]
    min_weight = 1

threshold = st.slider(
    "Minimum frekuensi ko-sitasi (threshold)",
    min_value=min_weight,
    max_value=max_weight,
    value=min_weight,
    step=1,
    help="Hanya hubungan dengan frekuensi ko-sitasi sama dengan atau lebih besar dari angka ini yang ditampilkan."
)

filtered = df[df["Frekuensi Ko-sitasi"] >= threshold].copy()

G = nx.Graph()
for _, row in filtered.iterrows():
    a, b = row["Referensi 1"], row["Referensi 2"]
    weight = int(row["Frekuensi Ko-sitasi"])
    if G.has_edge(a, b):
        G[a][b]["weight"] = max(G[a][b]["weight"], weight)
    else:
        G.add_edge(a, b, weight=weight)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pasangan pada CSV", f"{len(df):,}")
c2.metric("Pasangan setelah filter", f"{G.number_of_edges():,}")
c3.metric("Referensi / node", f"{G.number_of_nodes():,}")
c4.metric("Threshold aktif", threshold)

st.subheader("Jaringan Ko-Sitasi")
if G.number_of_edges() == 0:
    st.warning("Tidak ada hubungan yang memenuhi threshold ini. Coba turunkan angkanya.")
else:
    net = Network(
        height="720px",
        width="100%",
        bgcolor="#ffffff",
        font_color="#222222",
        directed=False,
        notebook=False
    )
    net.barnes_hut(
        gravity=-25000,
        central_gravity=0.25,
        spring_length=180,
        spring_strength=0.02,
        damping=0.09
    )

    for node in G.nodes():
        degree = G.degree(node)
        net.add_node(
            node,
            label=(node[:42] + "…") if len(node) > 43 else node,
            title=node,
            size=12 + min(degree * 3, 28)
        )

    for a, b, data in G.edges(data=True):
        w = data["weight"]
        net.add_edge(
            a, b,
            value=w,
            title=f"Frekuensi ko-sitasi: {w}",
            width=1 + min(w, 8)
        )

    net.set_options("""
    var options = {
      "nodes": {
        "shape": "dot",
        "font": {"size": 13, "face": "Arial"},
        "borderWidth": 1
      },
      "edges": {
        "smooth": {"type": "continuous"},
        "color": {"opacity": 0.55}
      },
      "interaction": {
        "hover": true,
        "navigationButtons": true,
        "keyboard": true
      },
      "physics": {
        "enabled": true,
        "stabilization": {"iterations": 180}
      }
    }
    """)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp:
        net.save_graph(tmp.name)
        html = Path(tmp.name).read_text(encoding="utf-8")
    components.html(html, height=740, scrolling=True)

st.subheader("Pasangan Referensi Terkuat")
top = (
    filtered.sort_values("Frekuensi Ko-sitasi", ascending=False)
    .head(20)
    .reset_index(drop=True)
)
st.dataframe(top, use_container_width=True, hide_index=True)

csv_out = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Unduh data setelah threshold",
    data=csv_out,
    file_name=f"hubungan_kositasi_threshold_{threshold}.csv",
    mime="text/csv"
)

st.caption(
    "Catatan: threshold menyaring pasangan referensi berdasarkan frekuensi ko-sitasi. "
    "Nilai yang lebih tinggi menghasilkan jaringan yang lebih selektif."
)
