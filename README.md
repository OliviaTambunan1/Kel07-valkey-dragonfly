# Benchmark Valkey vs DragonflyDB untuk Kebutuhan AI

Mata Kuliah 12S3102 Basis Data Lanjut — Institut Teknologi Del

```
Artha Liebe Siregar — 12S24010
Olivia Tambunan     — 12S24048
```

Repositori ini berisi seluruh kode, konfigurasi, dan hasil eksperimen untuk membandingkan
dua basis data key-value in-memory yang kompatibel dengan protokol Redis **Valkey** dan
**DragonflyDB** dan memetakan kecocokan keduanya terhadap kebutuhan sistem AI.

## Daftar Isi

- [Lingkungan Uji](#lingkungan-uji)
- [Dataset](#dataset)
- [Struktur Folder](#struktur-folder)
- [Cara Menjalankan](#cara-menjalankan)
- [Daftar Skrip](#daftar-skrip)
- [Hasil Eksperimen](#hasil-eksperimen)
- [Catatan Metodologi](#catatan-metodologi)

## Lingkungan Uji

Tabel berikut mencatat lingkungan uji **utama** (`results/`):

| Komponen                  | Spesifikasi                                                                                                                                |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Perangkat                 | Laptop Acer                                                                                                                                |
| Sistem Operasi            | Windows 11 Home Single Language                                                                                                            |
| CPU                       | Intel Core i5-13420H (2.10 GHz)                                                                                                            |
| RAM                       | 8 GB                                                                                                                                       |
| Virtualisasi              | Docker Desktop + WSL2                                                                                                                      |
| Batas WSL2 (`.wslconfig`) | `memory=4GB`, `processors=8`, `swap=2GB`                                                                                                   |
| Batas per kontainer       | 4 CPU, 3 GB memori, `maxmemory` 2 GB                                                                                                       |
| Image Valkey              | `valkey/valkey-bundle:9.1` (4 thread I/O)                                                                                                  |
| Image Dragonfly           | `v2.1.0` (4 proactor thread)                                                                                                               |
| Persistensi Valkey        | Dinonaktifkan permanen lewat `command: valkey-server --save ""` di `docker-compose.yml`                                                    |
| Persistensi Dragonfly     | Nonaktif secara bawaan (`snapshot_cron` kosong)                                                                                            |
| Metode pengujian          | Kedua basis data diuji **bergantian** (satu profil aktif pada satu waktu), tidak pernah berjalan bersamaan, agar tidak berebut sumber daya |

*(Uji ulang reproduktibilitas juga dilakukan di perangkat kedua — ASUS Vivobook `M1402IA`, AMD Ryzen 7 4800HS, RAM 16 GB, Docker `29.10.2`, Python `.venv` `3.12.0` — lihat detail lengkap di [`verifikasi/README.md`](verifikasi/README.md).)*

## Dataset

- **Sumber:** AG News (artikel berita berlabel kategori)
- **Jumlah record:** 100.000
- **Embedding:** MiniLM, 384 dimensi, dihasilkan dari teks tiap artikel
- **Query uji similarity search:** 1.000 query
- **Seed acak:** 42 (untuk reproduktibilitas pembagian data dan query)

## Struktur Folder

```
.
├── docker-compose.yml       # Definisi kedua basis data (profil valkey & dragonfly)
├── requirements.txt         # Dependensi Python
├── scripts/                 # Seluruh skrip persiapan data, benchmark, dan olah hasil
├── results/                 # Hasil akhir eksperimen utama (CSV, ringkasan, grafik, cek silang)
├── verifikasi/              # Bukti uji ulang (reproducibility check) & perbandingan lintas laptop
├── docs/gambar/             # Tangkapan layar bukti eksperimen (penamaan: NN_tahap_database)
└── ujicoba/                 # Percobaan awal dan arsip — BUKAN hasil final
```

## Cara Menjalankan

### 1. Persiapan lingkungan

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\siapkan_data.py
```

> **Catatan:** Pastikan virtual environment aktif (atau panggil `.venv\Scripts\python.exe` secara langsung) agar tidak muncul `ModuleNotFoundError: No module named 'redis'` akibat memakai Python global.

### 2. Menjalankan seluruh pengujian (ganti `valkey` dengan `dragonfly` untuk database kedua)

```powershell
docker compose --profile valkey up -d

python scripts\catat_lingkungan.py valkey
python scripts\bench_insert_read.py valkey
python scripts\bench_filter_agregasi.py valkey
python scripts\bench_update.py valkey
python scripts\bench_vector.py valkey

foreach ($i in 1..3) {
  python scripts\ukur_memori.py valkey
  Copy-Item results\memori_valkey.txt results\memori_valkey_$i.txt
}

docker compose --profile valkey down
```

### 3. Cek silang klien (dari dalam jaringan Docker, menghindari hambatan klien Python)

```powershell
docker compose --profile valkey up -d
1..3 | ForEach-Object {
  docker run --rm --network kel07-valkey-dragonfly_default --entrypoint valkey-benchmark `
    valkey/valkey-bundle:9.1 -h valkey -p 6379 -t set,get -n 1000000 -c 50 --threads 4 -r 100000 -d 256 --csv
} | Tee-Object results\crosscheck_valkey_1juta.txt
docker compose --profile valkey down
```

### 4. Mengolah hasil jadi tabel ringkasan dan grafik

```powershell
python scripts\olah_semua.py results
python scripts\grafik_tambahan.py
```

Menghasilkan `results\ringkasan_semua.csv` (rata-rata dan simpangan baku tiap operasi,
minimal 3 ulangan) serta grafik `grafik_ops_detik.png`, `grafik_p95_ms.png`,
`grafik_memori.png`, dan `grafik_disk.png`.

### 5. Demo sintaks pencarian dan vector search

```powershell
docker compose --profile valkey up -d
python scripts\demo_search.py valkey
docker compose --profile valkey down
```

### 6. Membandingkan hasil verifikasi lintas perangkat (opsional)

```powershell
python scripts\bandingkan_verifikasi.py
python scripts\grafik_verifikasi.py
```

Menghasilkan `verifikasi\perbandingan_ringkasan.csv`, `verifikasi\grafik_perbandingan_laptop.png`,
dan `verifikasi\grafik_konsistensi_memori_disk.png`.

## Daftar Skrip

| Skrip                      | Fungsi                                                                                            |
| -------------------------- | ------------------------------------------------------------------------------------------------- |
| `siapkan_data.py`          | Mengunduh dan menyiapkan dataset AG News + embedding                                              |
| `catat_lingkungan.py`      | Mencatat versi dan konfigurasi server (bagian `server`, `memory`, `persistence`)                  |
| `bench_insert_read.py`     | Benchmark bulk insert dan read by key (1 & 8 klien)                                               |
| `bench_filter_agregasi.py` | Benchmark query filter numerik dan agregasi (`FT.SEARCH`, `FT.AGGREGATE`)                         |
| `bench_update.py`          | Benchmark update field pada data yang sudah ada (1 & 8 klien)                                     |
| `bench_vector.py`          | Benchmark similarity search top-10 (KNN), termasuk recall@10, waktu dan memori bangun indeks      |
| `ukur_memori.py`           | Mengukur `used_memory` dan RSS pada 3 tahap: kosong, data dimuat, indeks siap                     |
| `demo_search.py`           | Demonstrasi sintaks `FT.CREATE`, `FT.SEARCH`, `FT.AGGREGATE`, KNN dengan filter                   |
| `olah_semua.py`            | Menggabungkan seluruh file CSV di `results/`, menghitung rata-rata/simpangan baku, membuat grafik |
| `grafik_tambahan.py`       | Membuat grafik perbandingan memori puncak (`grafik_memori.png`) dan disk (`grafik_disk.png`)      |
| `bandingkan_verifikasi.py` | Membandingkan `results/ringkasan_semua.csv` dan `verifikasi/ringkasan_semua.csv` beserta selisih  |
| `grafik_verifikasi.py`     | Membuat grafik perbandingan throughput serta konsistensi memori & disk lintas laptop              |

Seluruh pengujian performansi (operasi angka) diulang **minimal 3 kali**; hasil dilaporkan
sebagai rata-rata dan simpangan baku di `results\ringkasan_semua.csv`.

## Hasil Eksperimen

- Ringkasan lengkap (rata-rata, simpangan baku, seluruh operasi kedua basis data): `results\ringkasan_semua.csv`
- Grafik utama: `results\grafik_ops_detik.png`, `results\grafik_p95_ms.png`, `results\grafik_memori.png`, `results\grafik_disk.png`
- Hasil cek silang server (`valkey-benchmark`, 1 juta ops × 3): `results\crosscheck_valkey_1juta.txt`, `results\crosscheck_dragonfly_1juta.txt`
- Hasil mentah per jenis pengujian: `results\*.csv` dan `results\*.txt`
- Hasil uji ulang & perbandingan lintas perangkat: folder [`verifikasi/`](verifikasi/README.md) (`perbandingan_ringkasan.csv`, `grafik_perbandingan_laptop.png`, `grafik_konsistensi_memori_disk.png`, `crosscheck_*_1juta.txt`)

## Catatan Metodologi

- **Acuan angka utama:** seluruh angka yang dikutip pada laporan dan paper mengacu pada `results\ringkasan_semua.csv` (pengujian utama di satu perangkat agar perbandingan kedua DB adil). Folder `verifikasi/` digunakan sebagai bukti reproduktibilitas dan bahan diskusi pengaruh lingkungan uji.
- **Kesetaraan konfigurasi:** persistensi snapshot dinonaktifkan pada kedua DB (`--save ""` pada Valkey, bawaan nonaktif pada DragonflyDB) dengan batas kontainer yang sama (4 CPU, 3 GB memori, `maxmemory 2 GB`).
- **Isolasi beban:** kedua kontainer dijalankan secara bergantian, dan pengujian yang dilakukan di luar jaringan host dilengkapi cek silang `valkey-benchmark` di dalam jaringan Docker untuk memisahkan overhead klien Python dari performa server murni.
- **Reproduktibilitas:** seluruh pengujian performansi diulang minimal 3 kali dengan seed acak tetap (`42`) pada dataset yang sama (100.000 record AG News + 1.000 query embedding 384 dimensi).
