# Benchmark Valkey vs DragonflyDB untuk Kebutuhan AI (Kelompok 7)

Tugas Basis Data Lanjut (12S3102), Institut Teknologi Del.

## Lingkungan uji
- Laptop Acer, Windows 11 Home Single Language, CPU Intel Core i5-13420H (2.10 GHz), RAM 8 GB
- Docker Desktop + WSL2, dibatasi lewat .wslconfig: memory=4GB, processors=8, swap=2GB
- Valkey: valkey/valkey-bundle:9.1 (4 thread I/O), persistensi snapshot dimatikan permanen
  lewat `command: valkey-server --save ""` di docker-compose.yml
- Dragonfly: v2.1.0 (4 proactor thread), persistensi snapshot nonaktif secara bawaan
  (snapshot_cron kosong)
- Batas kontainer sama: 4 CPU, 3 GB memori, maxmemory 2 GB
- Kedua DB diuji bergantian, tidak berjalan bersamaan

## Dataset
AG News, 100.000 record, embedding MiniLM 384 dimensi, 1.000 query, seed 42.

## Struktur folder
- docker-compose.yml: instalasi kedua DB (profil valkey dan dragonfly)
- scripts/: persiapan data, benchmark, demo, olah hasil
- results/: hasil final (CSV mentah, ringkasan, grafik, cek silang, memori)
- verifikasi/: bukti uji ulang (reproducibility check) di laptop kedua beserta catatan perbandingan dengan `results/`
- docs/gambar/: tangkapan layar bukti
- ujicoba/: percobaan awal, BUKAN hasil final

## Cara menjalankan
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\siapkan_data.py

Catatan: pastikan virtual environment aktif (atau panggil `.venv\Scripts\python.exe` langsung) agar tidak muncul `ModuleNotFoundError: No module named 'redis'` akibat memakai Python global.

Per database (ganti valkey dengan dragonfly, port 6379/6380):
docker compose --profile valkey up -d
python scripts\catat_lingkungan.py valkey
python scripts\bench_insert_read.py valkey
python scripts\bench_filter_agregasi.py valkey
python scripts\bench_update.py valkey
python scripts\bench_vector.py valkey
python scripts\ukur_memori.py valkey
docker compose --profile valkey down

Cek silang klien (dari dalam jaringan Docker, untuk menghindari hambatan klien Python):
docker run --rm --network kel07-valkey-dragonfly_default --entrypoint valkey-benchmark \
  valkey/valkey-bundle:9.1 -h valkey -p 6379 -t set,get -n 1000000 -c 50 --threads 4 -r 100000 -d 256 --csv

Olah hasil dan buat grafik:
python scripts\olah_semua.py results
python scripts\grafik_tambahan.py

Demo sintaks pencarian dan vector:
python scripts\demo_search.py valkey