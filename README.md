# Warehouse / Stock Management

Starter project untuk 4 anggota: Vue 3 + Vite, FastAPI, dan Supabase PostgreSQL.

## Menjalankan backend (Windows CMD)
```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Cek http://127.0.0.1:8000/health

## Menjalankan frontend (terminal kedua)
```bat
cd frontend
npm install
npm run dev
```
Buka http://localhost:5173

## Penting
- Ini scaffold awal, belum ada database schema, authentication, CRUD, atau transaksi stok.
- Salin file .env.example menjadi .env dan isi kredensial yang benar, jangan commit .env.
- Folder kosong berisi .gitkeep supaya tetap tersimpan di Git.
