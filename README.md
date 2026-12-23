# API Catatan Pengeluaran Harian

REST API CRUD berbasis OOP dengan Python, FastAPI, dan SQLite (Python 3.10+).

## Cara menjalankan
    pip install -r requirements.txt
    uvicorn main:app --reload

Buka http://127.0.0.1:8000/docs untuk mencoba API.

## Endpoint
| Method | URL | Fungsi |
|---|---|---|
| POST | /pengeluaran | Tambah data |
| GET | /pengeluaran | Lihat semua |
| GET | /pengeluaran/{id} | Lihat satu |
| PUT | /pengeluaran/{id} | Ubah data |
| DELETE | /pengeluaran/{id} | Hapus data |

## Contoh body (POST/PUT)
    {"nama": "Nasi goreng", "kategori": "makanan", "jumlah": 15000, "tanggal": "2026-12-23"}
