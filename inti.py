"""Logika pemrosesan (diadaptasi dari skrip asli), tanpa tampilan."""
import re
import time
from itertools import combinations
from urllib.parse import quote

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import requests
from pyvis.network import Network

OPENALEX = "https://api.openalex.org/works"


def cari_kolom(df, pilihan):
    return next((k for k in df.columns if k.lower().strip() in pilihan), None)


def kolom_doi_judul(df):
    doi = cari_kolom(df, ["doi", "document doi", "digital object identifier"])
    judul = cari_kolom(df, ["title", "judul", "article title"])
    if doi is None or judul is None:
        raise ValueError("Kolom DOI atau judul tidak ditemukan di CSV.")
    return doi, judul


def normalisasi_doi(doi):
    if pd.isna(doi):
        return ""
    doi = str(doi).lower().strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    return re.sub(r"^doi:\s*", "", doi).strip()


def normalisasi_judul(judul):
    if pd.isna(judul):
        return ""
    judul = re.sub(r"[^\w\s]", "", str(judul).lower())
    return re.sub(r"\s+", " ", judul).strip()


# ---------- Deduplikasi ----------
def hapus_duplikat(df):
    kdoi, kjudul = kolom_doi_judul(df)
    hasil = df.copy()
    for kolom, fungsi in ((kdoi, normalisasi_doi), (kjudul, normalisasi_judul)):
        kunci = hasil[kolom].apply(fungsi)
        # Nilai kosong TIDAK dianggap duplikat satu sama lain
        hasil = hasil[~(kunci.duplicated() & (kunci != ""))]
    return hasil


# ---------- Unduh PDF (Unpaywall) ----------
def nama_file(judul):
    judul = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(judul))
    judul = re.sub(r"\s+", " ", judul).strip()
    return judul[:120] or "artikel"


def cari_url_pdf(doi, email):
    r = requests.get(f"https://api.unpaywall.org/v2/{quote(doi, safe='/')}",
                     params={"email": email}, timeout=30)
    if r.status_code != 200:
        return None
    data = r.json()
    for lokasi in [data.get("best_oa_location") or {}] + (data.get("oa_locations") or []):
        if lokasi.get("url_for_pdf"):
            return lokasi["url_for_pdf"]
    return None


def ambil_pdf(url):
    r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    if r.status_code == 200 and r.content.startswith(b"%PDF"):
        return r.content
    return None


# ---------- Ekstraksi referensi (OpenAlex) ----------
def _get_openalex(url, params, api_key):
    if api_key:
        params = {**params, "api_key": api_key}
    for percobaan in range(4):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code != 429:
            break
        time.sleep(2 ** percobaan)
    return r


def referensi_artikel(doi, api_key=""):
    """Kembalikan (daftar_referensi, status). Referensi diambil per 50 agar cepat."""
    url = f"{OPENALEX}/{quote('https://doi.org/' + doi, safe=':/')}"
    r = _get_openalex(url, {}, api_key)
    if r.status_code != 200:
        return [], f"HTTP {r.status_code}"
    ids = r.json().get("referenced_works") or []
    hasil, gagal = [], 0
    for i in range(0, len(ids), 50):
        batch = [x.rsplit("/", 1)[-1] for x in ids[i:i + 50]]
        r = _get_openalex(OPENALEX, {
            "filter": "openalex:" + "|".join(batch), "per-page": 50,
            "select": "id,title,authorships,publication_year,doi"}, api_key)
        if r.status_code != 200:
            gagal += len(batch)
            continue
        for ref in r.json().get("results", []):
            hasil.append({
                "Judul Referensi": ref.get("title"),
                "Penulis Referensi": "; ".join(
                    (a.get("author") or {}).get("display_name") or ""
                    for a in ref.get("authorships", [])),
                "Tahun": ref.get("publication_year"),
                "DOI Referensi": ref.get("doi"),
                "OpenAlex ID": ref.get("id"),
            })
    if gagal:
        return hasil, f"Sebagian gagal ({gagal} referensi)"
    return hasil, "Berhasil" if hasil else "Referensi tidak tersedia"


# ---------- Analisis jaringan ----------
def kelompokkan(df):
    wajib = {"Artikel Sumber", "DOI Artikel Sumber", "Judul Referensi",
             "Penulis Referensi", "Tahun", "DOI Referensi"}
    if wajib - set(df.columns):
        raise ValueError("Kolom kurang: " + ", ".join(sorted(wajib - set(df.columns))))
    per_artikel, judul_artikel, info_ref = {}, {}, {}
    for row in df.to_dict("records"):
        sumber = normalisasi_doi(row["DOI Artikel Sumber"]) or normalisasi_judul(row["Artikel Sumber"])
        doi = normalisasi_doi(row["DOI Referensi"])
        judul = normalisasi_judul(row["Judul Referensi"])
        if not doi and not judul:
            continue
        rid = "doi:" + doi if doi else "title:" + judul
        per_artikel.setdefault(sumber, set()).add(rid)
        judul_artikel.setdefault(sumber, str(row["Artikel Sumber"]))
        info_ref[rid] = str(row["Judul Referensi"])
    return per_artikel, judul_artikel, info_ref


def kositasi(df, min_sitasi=2, maks_node=100):
    """Graf ko-sitasi. Disaring agar tetap terbaca dan tidak membuat server kehabisan memori."""
    per_artikel, _, info = kelompokkan(df)
    jumlah = {}
    for refs in per_artikel.values():
        for r in refs:
            jumlah[r] = jumlah.get(r, 0) + 1
    dipilih = sorted((r for r, n in jumlah.items() if n >= min_sitasi),
                     key=lambda r: (-jumlah[r], r))[:maks_node]
    himpunan = set(dipilih)
    G = nx.Graph()
    G.add_nodes_from((r, {"judul": info[r]}) for r in dipilih)
    for refs in per_artikel.values():
        for a, b in combinations(sorted(refs & himpunan), 2):
            bobot = G.get_edge_data(a, b, {}).get("weight", 0)
            G.add_edge(a, b, weight=bobot + 1)
    tabel = pd.DataFrame(
        [(info[a], info[b], d["weight"]) for a, b, d in G.edges(data=True)],
        columns=["Referensi 1", "Referensi 2", "Frekuensi Ko-sitasi"])
    return G, tabel.sort_values("Frekuensi Ko-sitasi", ascending=False)


def coupling(df, min_bobot=1):
    per_artikel, judul, _ = kelompokkan(df)
    G = nx.Graph()
    G.add_nodes_from((a, {"judul": j}) for a, j in judul.items())
    for a, b in combinations(per_artikel, 2):
        sama = len(per_artikel[a] & per_artikel[b])
        if sama >= min_bobot:
            G.add_edge(a, b, weight=sama)
    tabel = pd.DataFrame(
        [(judul[a], judul[b], d["weight"]) for a, b, d in G.edges(data=True)],
        columns=["Artikel 1", "Artikel 2", "Referensi Sama"])
    return G, tabel.sort_values("Referensi Sama", ascending=False)


def graf_html(G, keterangan):
    net = Network(height="650px", width="100%", bgcolor="#ffffff",
                  font_color="#222222", cdn_resources="in_line")
    bersih = lambda t: re.sub(r"[<>]", "", t)
    for n, d in G.nodes(data=True):
        net.add_node(n, label=bersih(d["judul"])[:40], title=bersih(d["judul"]), size=15)
    for a, b, d in G.edges(data=True):
        net.add_edge(a, b, value=d["weight"], title=f"{d['weight']} {keterangan}")
    net.set_options("""{
      "nodes": {"shape": "dot", "font": {"size": 10}},
      "edges": {"smooth": {"type": "continuous"}, "color": {"opacity": 0.5}},
      "physics": {"barnesHut": {"gravitationalConstant": -5000, "springLength": 190}},
      "interaction": {"hover": true, "navigationButtons": true}
    }""")
    return net.generate_html()


def graf_png(G, judul_graf):
    fig, ax = plt.subplots(figsize=(16, 12))
    pos = nx.spring_layout(G, seed=42, weight="weight")
    nx.draw_networkx_nodes(G, pos, node_size=300, ax=ax)
    nx.draw_networkx_edges(G, pos, alpha=0.4, ax=ax,
                           width=[min(d["weight"], 5) for *_, d in G.edges(data=True)])
    nx.draw_networkx_labels(G, pos, font_size=6, ax=ax,
                            labels={n: d["judul"][:20].replace("$", "") for n, d in G.nodes(data=True)})
    ax.set_title(judul_graf)
    ax.axis("off")
    fig.tight_layout()
    from io import BytesIO
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=200)
    plt.close(fig)
    return buf.getvalue()
