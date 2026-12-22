# Verifikasi Reproduktibilitas Benchmark (Valkey vs DragonflyDB)

Dokumen ini mencatat hasil uji ulang (reproducibility check) repositori **Kelompok 7 — 12S3102 Basis Data Lanjut** pada perangkat Artha untuk memastikan seluruh skrip benchmark berjalan dengan baik dan hasilnya dapat direproduksi.

> **Catatan:** Sumber angka utama laporan dan paper tetap menggunakan folder `results/` (hasil utama Olivia) sesuai kesepakatan kelompok. Folder `verifikasi/` ini berfungsi sebagai bukti reproduktibilitas dan bahan perbandingan lintas lingkungan.

---

## 1. Tanggal & Spesifikasi Lingkungan Uji

- **Tanggal verifikasi:** 22 Desember 2026
- **Penguji:** Artha Liebe Siregar
- **Perangkat:** ASUS Vivobook (`LAPTOP-Q6LL240K`, model `M1402IA`)
- **CPU:** AMD Ryzen 7 4800HS with Radeon Graphics (2.90 GHz, x64)
- **RAM:** 16,0 GB terpasang (15,4 GB dapat digunakan, 2667 MT/s)
- **GPU:** AMD Radeon(TM) Graphics (496 MB)
- **Penyimpanan:** 477 GB (250 GB terpakai saat pengujian)
- **Sistem Operasi:** Windows 11 (Build `10.0.26300.10251`, 64-bit)
- **Kernel WSL2:** `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`
- **Docker:** `Docker version 29.10.2, build 57d3ebd`
- **Docker Compose:** `v5.8.1`
- **Python:**
  - Lingkungan virtual (`.venv`): `Python 3.12.0` *(digunakan untuk seluruh pengujian)*
  - Python global sistem: `Python 3.13.5` *(tidak memiliki paket proyek)*
- **Konfigurasi kontainer (`docker-compose.yml`):**
  - Valkey: `valkey/valkey-bundle:9.1` (`valkey_version: 9.1.5`), port `6379`, `--save "" --maxmemory 2gb --io-threads 4`, batas 4 CPU & 3 GB memori
  - DragonflyDB: `docker.dragonflydb.io/dragonflydb/dragonfly:v2.1.0` (`dragonfly_version: df-v2.1`), port `6380`, `--maxmemory=2gb --proactor_threads=4`, batas 4 CPU & 3 GB memori
  - Kedua DB diuji secara bergantian (tidak berjalan bersamaan).

*(Sebagai pembanding, lingkungan utama Olivia di `results/`: Laptop Acer, Windows 11, Intel Core i5-13420H, RAM 8 GB, WSL2 dibatasi 4 GB / 8 processor / swap 2 GB.)*

---

## 2. Status Eksekusi Skrip

| Skrip / Langkah | Valkey | DragonflyDB | Keterangan |
|---|---|---|---|
| `docker compose --profile <db> up -d` | Berhasil | Berhasil | Dragonfly mengunduh image `v2.1.0` terlebih dahulu |
| `scripts/catat_lingkungan.py <db>` | Berhasil* | Berhasil | Menghasilkan `lingkungan_<db>.txt` |
| `scripts/bench_insert_read.py <db>` | Berhasil* | Berhasil | 100.000 record, 3 ulangan, read 1 & 8 klien |
| `scripts/bench_filter_agregasi.py <db>` | Berhasil* | Berhasil | 3 ulangan (`filter_label`, `filter_panjang`, `agregasi`) |
| `scripts/bench_update.py <db>` | Berhasil | Berhasil | 3 ulangan, update 1 & 8 klien |
| `scripts/bench_vector.py <db>` | Berhasil | Berhasil | 3 ulangan, top-10 + recall@10 |
| `scripts/ukur_memori.py <db>` | Berhasil | Berhasil | Dijalankan 1× per DB setelah restart kontainer bersih |
| `docker compose --profile <db> down` | Berhasil | Berhasil | Kontainer & network dihapus bersih |
| `valkey-benchmark` (cek silang 1 juta ops) | Berhasil | Berhasil | 3 ulangan SET/GET (`-c 50 --threads 4 -d 256`) → `crosscheck_<db>_1juta.txt` |
| `scripts/olah_semua.py results` | Berhasil | — | Menghasilkan `ringkasan_semua.csv`, `grafik_ops_detik.png`, `grafik_p95_ms.png` |
| `scripts/grafik_tambahan.py` | Berhasil | — | Menghasilkan `grafik_memori.png`, `grafik_disk.png` |

*\*Output `valkey` untuk `catat_lingkungan.py`, `bench_insert_read.py`, dan `bench_filter_agregasi.py` sudah selesai dijalankan pada sesi sebelumnya sebelum `bench_update.py` dijalankan ulang.*

*Catatan cakupan:* `ukur_memori.py` dijalankan 1× per DB (bukan 3× seperti di `results/`). Detail versi Docker & engine tersimpan di `verifikasi/versi.txt`. Saat cek silang Dragonfly muncul peringatan `WARNING: Could not fetch server CONFIG` di stderr, namun pengujian tetap selesai normal.

---

## 3. Kendala, Pesan Error, dan Cara Memperbaiki

1. **Error impor modul `redis` saat memanggil `python` global**
   - **Pesan error:**
     ```text
     ModuleNotFoundError: No module named 'redis'
     ```
   - **Penyebab:** Perintah `python` mengarah ke Python global (`Python 3.13.5`) yang belum terpasang paket dari `requirements.txt`.
   - **Solusi:** Mengaktifkan virtual environment atau memanggil `.venv\Scripts\python.exe` (`Python 3.12.0`) secara langsung.

2. **Timeout koneksi localhost & penolakan akses config Docker saat dijalankan di dalam sandbox terminal agen**
   - **Pesan error:**
     ```text
     redis.exceptions.TimeoutError: Timeout connecting to server
     ```
     ```text
     WARNING: Error loading config file: open C:\Users\ASUS\.docker\config.json: Access is denied.
     unknown flag: --profile
     ```
   - **Penyebab:** Pembatasan sandbox memblokir koneksi TCP ke port localhost kontainer serta akses baca ke konfigurasi Docker CLI pengguna.
   - **Solusi:** Menjalankan perintah Docker dan skrip benchmark di terminal biasa (di luar sandbox). Ini bukan bug pada skrip repositori.

---

## 4. Perbandingan Singkat Hasil Verifikasi vs Olivia (`results/`)

Angka diambil dari rata-rata 3 ulangan pada `results/ringkasan_semua.csv` (Olivia) dan `verifikasi/ringkasan_semua.csv` (Artha).

### a. Throughput (`ops/detik`), Latensi Rata-rata (`ms`), dan Waktu

| Operasi | Klien | DB | Olivia (`results/`) | Artha (`verifikasi/`) |
|---|---:|---|---:|---:|
| `bulk_insert` | 1 | Valkey | 23.737 ops/dtk (4,23 dtk) | 25.803 ops/dtk (3,92 dtk) |
| `bulk_insert` | 1 | Dragonfly | 21.983 ops/dtk (4,58 dtk) | 21.495 ops/dtk (4,65 dtk) |
| `read` | 1 | Valkey | 2.369 ops/dtk (0,43 ms) | 1.044 ops/dtk (0,96 ms) |
| `read` | 1 | Dragonfly | 1.880 ops/dtk (0,54 ms) | 597 ops/dtk (1,67 ms) |
| `read` | 8 | Valkey | 9.663 ops/dtk (0,82 ms) | 4.625 ops/dtk (1,75 ms) |
| `read` | 8 | Dragonfly | 9.233 ops/dtk (0,85 ms) | 4.279 ops/dtk (1,86 ms) |
| `bangun_indeks` | 1 | Valkey | 2,2 dtk | 3,1 dtk |
| `bangun_indeks` | 1 | Dragonfly | 1,5 dtk | 1,4 dtk |
| `filter_label` | 1 | Valkey | 930 ops/dtk (1,09 ms) | 397 ops/dtk (2,59 ms) |
| `filter_label` | 1 | Dragonfly | 663 ops/dtk (1,51 ms) | 443 ops/dtk (2,26 ms) |
| `filter_panjang` | 1 | Valkey | 778 ops/dtk (1,29 ms) | 331 ops/dtk (3,14 ms) |
| `filter_panjang` | 1 | Dragonfly | 649 ops/dtk (1,56 ms) | 427 ops/dtk (2,34 ms) |
| `agregasi` | 1 | Valkey | 6,0 ops/dtk (176,1 ms) | 3,3 ops/dtk (330,2 ms) |
| `agregasi` | 1 | Dragonfly | 11,3 ops/dtk (87,5 ms) | 8,0 ops/dtk (121,2 ms) |
| `update` | 1 | Valkey | 2.385 ops/dtk (0,43 ms) | 681 ops/dtk (1,47 ms) |
| `update` | 1 | Dragonfly | 1.506 ops/dtk (0,66 ms) | 624 ops/dtk (1,60 ms) |
| `update` | 8 | Valkey | 6.437 ops/dtk (1,23 ms) | 2.937 ops/dtk (2,71 ms) |
| `update` | 8 | Dragonfly | 4.842 ops/dtk (1,63 ms) | 2.972 ops/dtk (2,66 ms) |
| `vector_top10` | 1 | Valkey | 1.088 ops/dtk (1,03 ms) | 419 ops/dtk (2,39 ms) |
| `vector_top10` | 1 | Dragonfly | 890 ops/dtk (1,13 ms) | 431 ops/dtk (2,32 ms) |
| Waktu indeks vektor | 1 | Valkey | 31,4 dtk | 82,9 dtk |
| Waktu indeks vektor | 1 | Dragonfly | 34,3 dtk | 46,9 dtk |

### b. Akurasi Vektor, Memori, dan Disk (Sangat Konsisten)

| Metrik | DB | Olivia (`results/`) | Artha (`verifikasi/`) |
|---|---|---|---|
| `recall@10` | Valkey | 0,908 | 0,903 |
| `recall@10` | Dragonfly | 0,901 | 0,902 |
| Memori data (`used_memory`) | Valkey | 228,3 MB | 228,3 MB |
| Memori data (`used_memory`) | Dragonfly | 218,7 MB | 218,7 MB |
| Tambahan memori indeks vektor | Valkey | +225,0 MB | +225,9 MB |
| Tambahan memori indeks vektor | Dragonfly | +40,9 MB | +40,9 MB |
| Memori puncak (`indeks siap`) | Valkey | 461,1 MB (RSS 519,8 MB) | 462,0 MB (RSS 514,6 MB) |
| Memori puncak (`indeks siap`) | Dragonfly | 259,6 MB (RSS 343,3 MB) | 259,6 MB (RSS 354,3 MB) |
| Ukuran snapshot disk | Valkey | 171,9 MB | 171,9 MB |
| Ukuran snapshot disk | Dragonfly | 173,6 MB | 173,6 MB |

### c. Cek Silang Server (`valkey-benchmark`, 1 juta operasi × 3 ulangan)

| Operasi | DB | Olivia (`results/`, RPS) | Artha (`verifikasi/`, RPS) |
|---|---|---:|---:|
| `SET` | Valkey | 210.261–249.813 | 75.358–88.849 |
| `GET` | Valkey | 249.875–266.596 | 78.364–93.006 |
| `SET` | Dragonfly | 173.792–199.840 | 72.690–78.394 |
| `GET` | Dragonfly | 173.822–181.554 | 81.579–81.606 |

### d. Ringkasan Temuan Verifikasi

- **Reproduktibilitas terkonfirmasi:** Semua skrip berjalan tanpa bug kode pada repositori. Metrik yang tidak bergantung pada kecepatan CPU/latensi klien (memori data, overhead indeks vektor, ukuran snapshot disk, dan `recall@10`) hampir identik antara kedua laptop.
- **Pola yang tetap sama:** DragonflyDB konsisten jauh lebih hemat memori untuk indeks vektor (~40,9 MB vs ~225–226 MB pada Valkey), unggul pada `agregasi`, serta membangun indeks filter lebih cepat; Valkey konsisten sedikit lebih unggul pada `bulk_insert` dan `read`.
- **Perbedaan akibat lingkungan uji:** Throughput absolut di laptop Artha lebih rendah pada operasi per-request klien Python (read, filter, update, vector search) karena perbedaan karakteristik perangkat/WSL2. Menariknya, di laptop Artha, DragonflyDB justru sedikit lebih cepat daripada Valkey pada `filter_label`, `filter_panjang`, `update` (8 klien), `vector_top10`, dan waktu bangun indeks vektor (46,9 dtk vs 82,9 dtk). Hal ini memperkuat argumen analisis kritis bahwa hasil performa absolut sangat dipengaruhi lingkungan uji dan bukan keunggulan mutlak satu basis data.
