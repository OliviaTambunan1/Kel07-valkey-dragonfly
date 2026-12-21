# Benchmark Valkey vs DragonflyDB untuk Kebutuhan AI (Kelompok 7)

Tugas Basis Data Lanjut (12S3102), Institut Teknologi Del.
Membandingkan dua basis data key-value in-memory yang kompatibel dengan protokol Redis.

## Lingkungan uji
- Laptop Acer, Windows 11, CPU [ISI], RAM [ISI]
- Docker Desktop + WSL2 (dibatasi 8 CPU dan 4 GB lewat .wslconfig)
- Valkey: valkey/valkey-bundle:9.1 (4 thread I/O)
- Dragonfly: v2.1.0 (4 proactor thread)
- Batas kontainer sama: 4 CPU, 3 GB memori, maxmemory 2 GB
- Persistensi: [ISI: snapshot aktif atau dimatikan di kedua DB]
- Kedua DB diuji bergantian, tidak berjalan bersamaan

## Dataset
AG News, 100.000 record, embedding MiniLM 384 dimensi, 1.000 query, seed 42.

## Struktur folder
- docker-compose.yml: instalasi kedua DB (profil valkey dan dragonfly)
- scripts/: skrip persiapan data, benchmark, demo, dan olah hasil
- results/: hasil run final (CSV mentah)
- docs/gambar/: tangkapan layar bukti
- ujicoba/: percobaan awal, BUKAN hasil final (nilai disk Dragonfly di dalamnya keliru)

## Cara menjalankan
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\siapkan_data.py

docker compose --profile valkey up -d
python scripts\bench_insert_read.py valkey
python scripts\bench_filter_agregasi.py valkey
python scripts\bench_update.py valkey
docker compose --profile valkey down
(ulangi dengan dragonfly)

python scripts\olah_hasil.py results

Demo sintaks pencarian dan vector: python scripts\demo_search.py valkey