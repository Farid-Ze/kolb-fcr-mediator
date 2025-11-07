# Kolb-FCR Mediator Platform

Platform rekomendasi intervensi pembelajaran berbasis Kolb ELT dan Forced Cycle Rotation untuk Mediator.

## 🎯 Tujuan

Membantu mediator memberikan rekomendasi intervensi objektif berbasis data untuk mahasiswa, meningkatkan retensi dan efisiensi coaching.

## 📋 Prasyarat

- Docker Desktop (harus dijalankan terlebih dahulu)
- Git
- Google OAuth credentials (untuk produksi)

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/Farid-Ze/kolb-fcr-mediator.git
cd kolb-fcr-mediator
```

### 2. Setup Environment

Salin `.env.example` menjadi `.env`:

```bash
# Windows PowerShell
Copy-Item .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` dan isi kredensial Google OAuth Anda:

- `GOOGLE_CLIENT_ID`: Client ID dari Google Cloud Console
- `GOOGLE_CLIENT_SECRET`: Client Secret dari Google Cloud Console

> **Catatan**: Untuk development lokal, Anda bisa menggunakan placeholder yang sudah disediakan di `.env.example`

### 3. Jalankan dengan Docker

**PENTING**: Pastikan Docker Desktop sudah berjalan!

```bash
docker compose up --build
```

Tunggu hingga semua service berjalan (pertama kali akan download image dan build, memakan waktu beberapa menit).

### 4. Akses Aplikasi

- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **Web Dashboard**: http://localhost:3000
- **PostgreSQL**: localhost:5432 (user: app, password: app, db: kolb)
- **Redis**: localhost:6379

## 📁 Struktur Project

```
kolb-fcr-mediator/
├── docs/                    # Dokumentasi baseline (HCI, Evidence, Data Model)
│   ├── README_BASELINE.md
│   ├── Mental_Model_HCI.md
│   ├── Evidence_Base.md
│   └── ...
├── api/                     # FastAPI Backend
│   ├── routers/            # API endpoints
│   ├── services/           # Business logic
│   ├── main.py             # App entry point
│   └── requirements.txt    # Python dependencies
├── web/                     # Web Frontend (placeholder)
│   ├── server.js
│   └── package.json
├── db/                      # Database schemas
│   └── schema.sql          # PostgreSQL DDL
├── docker-compose.yml       # Docker orchestration
└── .env.example            # Environment template
```

## 🔧 Development

### Menjalankan Tanpa Docker

**API (FastAPI)**:

```bash
cd api
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Web (Node.js)**:

```bash
cd web
npm ci
npm run dev
```

**Database**:
Anda perlu PostgreSQL dan Redis berjalan lokal, lalu update `DATABASE_URL` di `.env`.

### Melihat Logs

```bash
# Semua services
docker compose logs -f

# Specific service
docker compose logs -f api
docker compose logs -f web
docker compose logs -f db
```

### Stop Services

```bash
# Graceful stop
docker compose down

# Stop dan hapus volumes (reset database)
docker compose down -v
```

## 📚 Dokumentasi

Lihat folder `docs/` untuk dokumentasi lengkap:

- **Model Mental HCI**: Prinsip interaksi manusia-komputer
- **Evidence Base**: Landasan akademik dan psikometrik
- **Data Model**: ERD dan schema database
- **Policy Evaluation**: Rencana evaluasi kebijakan (OPE)

## 🎯 Acceptance Criteria Minggu-1

✅ Skor 4D (AC, CE, RO, AE) + 2D (Grasping, Transforming) dengan ω  
✅ Rekomendasi Axis→Quadrant (LinTS) + alasan & confidence  
✅ Prediksi resistensi + micro-training mediator  
✅ Workflow asinkron (assign tidak harus realtime)

## 🔐 Security Note

⚠️ **JANGAN** commit file `.env` ke repository!  
File ini sudah ditambahkan ke `.gitignore`.

## 📝 License

[Sesuai kebijakan institusi]

## 👥 Team

- Farid Zelayaran (Farid-Ze)
- Contributors welcome!

## 🐛 Troubleshooting

### Docker Error: "Cannot find pipe"

**Solusi**: Start Docker Desktop terlebih dahulu.

### Port Already in Use

**Solusi**: Ubah port di `docker-compose.yml` atau stop service yang menggunakan port tersebut.

### Database Connection Error

**Solusi**: Pastikan service `db` sudah running dengan `docker compose ps`.

## 📞 Support

Untuk pertanyaan atau issue, silakan buka GitHub Issues di repository ini.
