import io
import json
import os
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st

import inti
import kueri

AKAR = Path(__file__).resolve().parent
st.set_page_config(page_title="Alat SLR & Bibliometrik", page_icon="📚", layout="wide")


# ---------- Utilitas ----------
def rahasia(nama):
    try:
        return st.secrets.get(nama, "")
    except Exception:  # secrets.toml belum dibuat
        return ""


def folder_sesi():
    """Tiap pengguna punya folder sementara sendiri agar hasilnya tidak tercampur."""
    if "folder" not in st.session_state:
        st.session_state.folder = tempfile.mkdtemp(prefix="slr_")
    return Path(st.session_state.folder)


def ke_csv(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def tombol_csv(df, nama):
    st.download_button(f"⬇️ {nama}", ke_csv(df), nama, "text/csv", on_click="ignore")


def pilih_data(kunci_sesi, contoh, label):
    """Sumber data: unggahan, hasil langkah sebelumnya, atau contoh."""
    pilihan = ["Unggah CSV", "Contoh data"]
    if kunci_sesi in st.session_state:
        pilihan.insert(0, "Hasil langkah sebelumnya")
    sumber = st.radio("Sumber data", pilihan, horizontal=True, key=f"sumber_{label}")
    if sumber == "Hasil langkah sebelumnya":
        df = st.session_state[kunci_sesi]
    elif sumber == "Contoh data":
        df = pd.read_csv(AKAR / "contoh_data" / contoh)
    else:
        berkas = st.file_uploader(label, type="csv")
        if berkas is None:
            st.info("Unggah file CSV untuk melanjutkan.")
            st.stop()
        try:
            df = pd.read_csv(berkas)
        except Exception as e:
            st.error(f"CSV tidak bisa dibaca (mungkin rusak setelah disimpan ulang di Excel): {e}")
            st.stop()
    st.caption(f"{len(df):,} baris")
    return df


# ---------- 1. Pencarian ----------
def halaman_cari():
    st.header("1. Pencarian artikel")
    st.write("Scopus, Web of Science, dan ScienceDirect. API key hanya dipakai untuk "
             "pencarian dan tidak disimpan ke file.")
    ada_secret = bool(rahasia("SCOPUS_API_KEY"))
    key_scopus = st.text_input("API key Elsevier (Scopus & ScienceDirect)", type="password",
                               placeholder="Terisi dari Secrets" if ada_secret else "")
    key_wos = st.text_input("API key Web of Science (opsional)", type="password")
    email = st.text_input("Email (dianjurkan, untuk OpenAlex)")

    database = st.multiselect("Database", ["scopus", "wos", "sciencedirect"],
                              default=["scopus", "sciencedirect"])
    a, b = st.columns(2)
    mulai = a.number_input("Tahun mulai", 1990, 2100, kueri.TAHUN_MULAI)
    akhir = b.number_input("Tahun akhir", 1990, 2100, kueri.TAHUN_AKHIR)
    q_scopus = st.text_area("Kueri Scopus", kueri.SCOPUS, height=160)
    q_wos = st.text_area("Kueri Web of Science", kueri.WOS, height=130)
    q_sd = st.text_area("Kueri ScienceDirect (JSON, maks 250 karakter per field)",
                        json.dumps(kueri.SCIENCEDIRECT, indent=2), height=220)
    lengkapi = st.checkbox("Lengkapi abstrak (OpenAlex & Semantic Scholar)", value=True)

    keluar = folder_sesi() / "pencarian"
    if st.button("Jalankan pencarian", type="primary"):
        key_scopus = key_scopus.strip() or rahasia("SCOPUS_API_KEY")
        key_wos = key_wos.strip() or rahasia("WOS_API_KEY")
        if not database:
            st.error("Pilih minimal satu database.")
            st.stop()
        if akhir < mulai:
            st.error("Tahun akhir harus sama atau setelah tahun mulai.")
            st.stop()
        try:
            sd = json.loads(q_sd)
        except json.JSONDecodeError as e:
            st.error(f"JSON kueri ScienceDirect salah: {e}")
            st.stop()

        keluar.mkdir(parents=True, exist_ok=True)
        for lama in keluar.glob("*.*"):
            lama.unlink()
        cfg = folder_sesi() / "kueri.json"
        cfg.write_text(json.dumps({"tahun_mulai": mulai, "tahun_akhir": akhir,
                                   "scopus": q_scopus, "wos": q_wos,
                                   "sciencedirect": sd}), encoding="utf-8")
        perintah = [sys.executable, "-u", str(AKAR / "slr_fetch.py"), "--sources", *database,
                    "--config", str(cfg), "--out", str(keluar)]
        if email:
            perintah += ["--email", email]
        if not lengkapi:
            perintah.append("--no-enrich")
        # Proses terpisah: key tiap pengguna tidak saling tercampur
        env = {**os.environ, "SCOPUS_API_KEY": key_scopus, "WOS_API_KEY": key_wos,
               "PYTHONIOENCODING": "utf-8"}

        kotak, baris = st.empty(), []
        with st.spinner("Mencari..."):
            proses = subprocess.Popen(perintah, env=env, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, encoding="utf-8")
            for teks in proses.stdout:
                baris.append(teks.rstrip())
                kotak.code("\n".join(baris[-20:]))
            proses.wait()
        if proses.returncode == 0:
            st.session_state.artikel = pd.read_csv(keluar / "hasil_gabungan.csv")
            st.success("Pencarian selesai.")
        else:
            st.session_state.pop("artikel", None)
            st.error("Pencarian gagal. Baca log di atas.")

    if (keluar / "hasil_gabungan.csv").exists():
        df = pd.read_csv(keluar / "hasil_gabungan.csv")
        st.metric("Artikel unik", len(df))
        st.dataframe(df, hide_index=True)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in keluar.glob("*.*"):
                z.write(f, f.name)
        st.download_button("⬇️ Semua hasil (CSV, RIS untuk Rayyan, log PRISMA)",
                           buf.getvalue(), "hasil_pencarian.zip", on_click="ignore")


# ---------- 2. Deduplikasi ----------
def halaman_duplikat():
    st.header("2. Hapus duplikat")
    df = pilih_data("artikel", "hasil_gabungan.csv", "CSV hasil pencarian")
    try:
        bersih = inti.hapus_duplikat(df)
    except ValueError as e:
        st.error(str(e))
        return
    st.session_state.bersih = bersih
    a, b, c = st.columns(3)
    a.metric("Sebelum", len(df))
    b.metric("Sesudah", len(bersih))
    c.metric("Duplikat dihapus", len(df) - len(bersih))
    st.dataframe(bersih, hide_index=True)
    tombol_csv(bersih, "hasil_tanpa_duplikat.csv")


# ---------- 3. Unduh PDF ----------
def halaman_pdf():
    st.header("3. Unduh PDF open access")
    df = pilih_data("bersih", "hasil_gabungan.csv", "CSV artikel")
    email = st.text_input("Email kamu (wajib untuk Unpaywall)")
    maks = st.number_input("Maksimum artikel diproses", 1, 200, min(max(len(df), 1), 50))

    if st.button("Mulai unduh", type="primary"):
        if "@" not in email:
            st.error("Isi email yang valid.")
            return
        try:
            kdoi, kjudul = inti.kolom_doi_judul(df)
        except ValueError as e:
            st.error(str(e))
            return
        data = df.head(int(maks))
        bar, laporan, buf, total = st.progress(0.0), [], io.BytesIO(), 0
        with zipfile.ZipFile(buf, "w") as z:
            for i, row in enumerate(data.to_dict("records"), 1):
                doi = inti.normalisasi_doi(row[kdoi])
                judul, berkas = row[kjudul], ""
                bar.progress(i / len(data), f"{i}/{len(data)}: {str(judul)[:80]}")
                if total > 200 * 1024 * 1024:
                    status = "Dilewati (batas 200 MB tercapai)"
                elif not doi:
                    status = "DOI kosong"
                else:
                    try:
                        url = inti.cari_url_pdf(doi, email)
                        isi = inti.ambil_pdf(url) if url else None
                        if isi:
                            berkas = f"{i:03d} {inti.nama_file(judul)}.pdf"
                            z.writestr(berkas, isi)
                            total += len(isi)
                            status = "Berhasil"
                        else:
                            status = ("Link tersedia, tetapi gagal download" if url
                                      else "PDF OA tidak ditemukan")
                    except Exception as e:
                        status = f"Error: {str(e)[:150]}"
                    time.sleep(1)
                laporan.append({"Title": judul, "DOI": doi, "Status": status, "File PDF": berkas})
            z.writestr("laporan_download_pdf.csv", ke_csv(pd.DataFrame(laporan)))
        st.session_state.pdf = (pd.DataFrame(laporan), buf.getvalue())

    if "pdf" in st.session_state:
        laporan, isi_zip = st.session_state.pdf
        st.metric("PDF berhasil", int((laporan["Status"] == "Berhasil").sum()))
        st.dataframe(laporan, hide_index=True)
        st.download_button("⬇️ pdf_artikel.zip", isi_zip, "pdf_artikel.zip", on_click="ignore")


# ---------- 4. Ekstraksi referensi ----------
def halaman_referensi():
    st.header("4. Ekstraksi referensi")
    df = pilih_data("bersih", "hasil_gabungan.csv", "CSV artikel")
    key = st.text_input("API key OpenAlex (gratis, dari openalex.org/settings/api)",
                        type="password") or rahasia("OPENALEX_API_KEY")

    if st.button("Ekstrak referensi", type="primary"):
        try:
            kdoi, kjudul = inti.kolom_doi_judul(df)
        except ValueError as e:
            st.error(str(e))
            return
        bar, semua, laporan = st.progress(0.0), [], []
        for i, row in enumerate(df.to_dict("records"), 1):
            doi = inti.normalisasi_doi(row[kdoi])
            judul = row[kjudul]
            bar.progress(i / len(df), f"{i}/{len(df)}: {str(judul)[:80]}")
            refs, status = [], "DOI kosong"
            if doi:
                try:
                    refs, status = inti.referensi_artikel(doi, key)
                except Exception as e:
                    # Pesan requests bisa memuat URL berisi API key
                    status = f"Error: {type(e).__name__}"
            semua += [{"Artikel Sumber": judul, "DOI Artikel Sumber": doi, **r} for r in refs]
            laporan.append({"Judul Artikel": judul, "DOI": doi,
                            "Jumlah Referensi": len(refs), "Status": status})
        hasil = pd.DataFrame(semua)
        st.session_state.ekstraksi = (hasil, pd.DataFrame(laporan))
        if not hasil.empty:
            st.session_state.referensi = hasil

    if "ekstraksi" in st.session_state:
        hasil, laporan = st.session_state.ekstraksi
        st.metric("Total referensi", len(hasil))
        st.dataframe(laporan, hide_index=True)
        tombol_csv(hasil, "semua_referensi.csv")
        tombol_csv(laporan, "laporan_ekstraksi.csv")


# ---------- 5 & 6. Jaringan ----------
def tampilkan_graf(G, tabel, nama, judul_graf, keterangan):
    a, b = st.columns(2)
    a.metric("Node", G.number_of_nodes())
    b.metric("Hubungan", G.number_of_edges())
    if G.number_of_nodes() == 0:
        st.warning("Tidak ada data yang memenuhi filter. Turunkan batas minimum.")
        return
    if G.number_of_edges() > 5000:
        st.warning("Hubungan terlalu banyak untuk digambar. Perketat filter.")
        tombol_csv(tabel, f"{nama}.csv")
        return
    html = inti.graf_html(G, keterangan)
    st.iframe(html, height=680)
    st.dataframe(tabel, hide_index=True)
    tombol_csv(tabel, f"{nama}.csv")
    st.download_button("⬇️ Graf interaktif (HTML)", html, f"{nama}.html", "text/html",
                       on_click="ignore")
    if st.checkbox("Siapkan gambar PNG"):
        st.download_button("⬇️ PNG", inti.graf_png(G, judul_graf), f"{nama}.png",
                           "image/png", on_click="ignore")


def halaman_kositasi():
    st.header("5. Analisis ko-sitasi")
    df = pilih_data("referensi", "semua_referensi.csv", "CSV semua_referensi")
    a, b = st.columns(2)
    minimum = a.slider("Referensi dikutip minimal oleh ... artikel", 1, 10, 2)
    maks = b.slider("Maksimum node", 20, 300, 100, 10)
    judul = st.text_input("Judul graf", "Co-Citation Network")
    try:
        G, tabel = inti.kositasi(df, minimum, maks)
    except ValueError as e:
        st.error(str(e))
        return
    tampilkan_graf(G, tabel, "kositasi", judul, "kali ko-sitasi")


def halaman_coupling():
    st.header("6. Bibliographic coupling")
    df = pilih_data("referensi", "semua_referensi.csv", "CSV semua_referensi")
    minimum = st.slider("Minimum referensi yang sama", 1, 20, 1)
    judul = st.text_input("Judul graf", "Bibliographic Coupling Network")
    try:
        G, tabel = inti.coupling(df, minimum)
    except ValueError as e:
        st.error(str(e))
        return
    tampilkan_graf(G, tabel, "bibliographic_coupling", judul, "referensi sama")


st.navigation([
    st.Page(halaman_cari, title="1. Pencarian", url_path="pencarian", default=True),
    st.Page(halaman_duplikat, title="2. Hapus duplikat", url_path="duplikat"),
    st.Page(halaman_pdf, title="3. Unduh PDF", url_path="pdf"),
    st.Page(halaman_referensi, title="4. Ekstraksi referensi", url_path="referensi"),
    st.Page(halaman_kositasi, title="5. Ko-sitasi", url_path="kositasi"),
    st.Page(halaman_coupling, title="6. Bibliographic coupling", url_path="coupling"),
]).run()
