import sys, time, csv, os
import numpy as np
import pandas as pd
import redis
from bench_insert_read import muat, PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])
ULANGAN = 3
rng = np.random.default_rng(42)

data = pd.read_parquet("data/records.parquet").to_dict("records")
vektor = np.load("data/vektor.npy")

r.flushall()
muat(r, data, vektor)
print("Data dimuat:", r.dbsize(), "record")

mulai = time.perf_counter()
r.execute_command("FT.CREATE", "idx_f", "ON", "HASH", "PREFIX", 1, "doc:",
                  "SCHEMA", "label", "NUMERIC", "panjang", "NUMERIC")
while True:
    n = r.execute_command("FT.SEARCH", "idx_f", "@label:[-inf +inf]", "LIMIT", 0, 0)[0]
    if n == 100000:
        break
    time.sleep(1)
waktu_indeks = time.perf_counter() - mulai
print(f"Indeks siap setelah {waktu_indeks:.1f} detik")

os.makedirs("results", exist_ok=True)
file_csv = "results/filter_agregasi.csv"
kolom = ["db", "operasi", "klien", "ulangan", "ops_detik", "rata_ms",
         "p95_ms", "p99_ms", "total_detik", "memori_mb", "disk_mb"]
baru = not os.path.exists(file_csv)
f = open(file_csv, "a", newline="")
tulis = csv.DictWriter(f, fieldnames=kolom)
if baru:
    tulis.writeheader()

def memori():
    return round(r.info("memory")["used_memory"] / 1024 / 1024, 1)

def ukur(nama, jumlah, fungsi, ulangan):
    for i in range(30):          # pemanasan
        fungsi(i)
    lat = []
    mulai = time.perf_counter()
    for i in range(jumlah):
        t = time.perf_counter()
        fungsi(i)
        lat.append((time.perf_counter() - t) * 1000)
    total = time.perf_counter() - mulai
    baris = {"db": db, "operasi": nama, "klien": 1, "ulangan": ulangan,
             "ops_detik": round(jumlah / total), "rata_ms": round(float(np.mean(lat)), 3),
             "p95_ms": round(float(np.percentile(lat, 95)), 3),
             "p99_ms": round(float(np.percentile(lat, 99)), 3),
             "total_detik": round(total, 2), "memori_mb": memori(), "disk_mb": ""}
    tulis.writerow(baris)
    print(baris)

label = rng.integers(0, 4, 1000)
awal = rng.integers(50, 300, 1000)

for u in range(1, ULANGAN + 1):
    ukur("filter_label", 500, lambda i: r.execute_command(
        "FT.SEARCH", "idx_f", f"@label:[{label[i]} {label[i]}]", "NOCONTENT", "LIMIT", 0, 10), u)
    ukur("filter_panjang", 500, lambda i: r.execute_command(
        "FT.SEARCH", "idx_f", f"@panjang:[{awal[i]} {awal[i] + 100}]", "NOCONTENT", "LIMIT", 0, 10), u)
    ukur("agregasi", 50, lambda i: r.execute_command(
        "FT.AGGREGATE", "idx_f", "@label:[-inf +inf]", "LOAD", 1, "@label",
        "GROUPBY", 1, "@label", "REDUCE", "COUNT", 0, "AS", "jumlah"), u)

tulis.writerow({"db": db, "operasi": "bangun_indeks", "klien": 1, "ulangan": 1,
                "ops_detik": "", "rata_ms": "", "p95_ms": "", "p99_ms": "",
                "total_detik": round(waktu_indeks, 1), "memori_mb": memori(), "disk_mb": ""})
f.close()
print("Selesai. Hasil di", file_csv)