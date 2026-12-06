# Aplikasi Analisis Ko-Sitasi

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Buat repository GitHub baru.
2. Unggah `app.py` dan `requirements.txt` ke repository.
3. Buka https://share.streamlit.io/ dan masuk dengan akun GitHub.
4. Pilih **Create app**, pilih repository, branch, dan `app.py`.
5. Klik **Deploy**.
6. Setelah aplikasi terbuka, unggah CSV hasil analisis ko-sitasi.

## Format CSV
Aplikasi membutuhkan tiga kolom:
- `Referensi 1`
- `Referensi 2`
- `Frekuensi Ko-sitasi`

Pastikan CSV yang diunggah merupakan hasil analisis ko-sitasi untuk topik Analisis Sentimen Bahasa Indonesia, bukan dataset Remote Sensing lama.
