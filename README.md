# Benchmark Valkey vs DragonflyDB untuk Kebutuhan AI (Kelompok 7)

Tugas Basis Data Lanjut (12S3102), Institut Teknologi Del.

## Lingkungan uji
- Laptop Acer, Windows 11 Home Single Language, CPU Intel Core i5-13420H (2.10 GHz), RAM 8 GB
- Docker Desktop + WSL2 (dibatasi 8 CPU dan 4 GB lewat .wslconfig)
- Valkey valkey/valkey-bundle:9.1 (4 thread I/O), Dragonfly v2.1.0 (4 proactor thread)
- Batas kontainer sama: 4 CPU, 3 GB memori, maxmemory 2 GB. Kedua DB diuji bergantian.
- Persistensi: [ISI dari results/lingkungan_*.txt]

## Dataset
AG News, 100.000 record, embedding MiniLM 384 dimensi, 1.000 query, seed 42.

## Struktur folder
- docker-compose.yml: instalasi kedua DB (profil valkey dan dragonfly)
- scripts/: persiapan data, benchmark, demo, olah hasil
- results/: hasil final (CSV mentah, ringkasan, grafik, cek silang, memori)
- docs/gambar/: tangkapan layar bukti
- ujicoba/: percobaan awal, BUKAN hasil final

## Cara menjalankan
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\siapkan_data.py

Per database (ganti valkey dengan dragonfly):
docker compose --profile valkey up -d
python scripts\catat_lingkungan.py valkey
python scripts\bench_insert_read.py valkey
python scripts\bench_filter_agregasi.py valkey
python scripts\bench_update.py valkey
python scripts\bench_vector.py valkey
python scripts\ukur_memori.py valkey
docker compose --profile valkey down

Olah hasil: python scripts\olah_semua.py results
Demo sintaks pencarian dan vector: python scripts\demo_search.py valkey