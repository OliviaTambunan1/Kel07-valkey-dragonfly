# Benchmark Valkey vs DragonflyDB (Kelompok 7)

## Persiapan
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\siapkan_data.py
```

## Menjalankan (bergantian: valkey atau dragonfly)
```
docker compose --profile valkey up -d
python scripts\bench_insert_read.py valkey
docker compose --profile valkey down
```


## Mengolah hasil
```
python scripts\olah_hasil.py results
```
Menghasilkan `ringkasan.csv` (rata-rata dan simpangan baku) dan grafik PNG.