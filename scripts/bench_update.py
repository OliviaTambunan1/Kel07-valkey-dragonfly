import sys, time, csv, os
import numpy as np
import pandas as pd
import redis
from concurrent.futures import ThreadPoolExecutor
from bench_insert_read import muat, PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])
ULANGAN = 3
JUMLAH = 20000
rng = np.random.default_rng(42)

data = pd.read_parquet("data/records.parquet").to_dict("records")
vektor = np.load("data/vektor.npy")
r.flushall()
muat(r, data, vektor)
assert r.dbsize() == 100000
print("Data dimuat:", r.dbsize(), "record")

os.makedirs("results", exist_ok=True)
file_csv = "results/update.csv"
kolom = ["db", "operasi", "klien", "ulangan", "ops_detik", "rata_ms",
         "p95_ms", "p99_ms", "total_detik", "memori_mb", "disk_mb"]
baru = not os.path.exists(file_csv)
f = open(file_csv, "a", newline="")
tulis = csv.DictWriter(f, fieldnames=kolom)
if baru:
    tulis.writeheader()

def kerja(potongan):
    c = redis.Redis(port=PORT[db])
    lat = []
    for k, v in potongan:
        t = time.perf_counter()
        c.hset(f"doc:{k}", "label", int(v))
        lat.append((time.perf_counter() - t) * 1000)
    return lat

for klien in (1, 8):
    for u in range(1, ULANGAN + 1):
        kunci = rng.integers(0, 100000, JUMLAH)
        nilai = rng.integers(0, 4, JUMLAH)
        pasangan = list(zip(kunci.tolist(), nilai.tolist()))
        potongan = [pasangan[i::klien] for i in range(klien)]
        mulai = time.perf_counter()
        with ThreadPoolExecutor(max_workers=klien) as ex:
            hasil = list(ex.map(kerja, potongan))
        total = time.perf_counter() - mulai
        lat = [x for h in hasil for x in h]
        assert r.dbsize() == 100000                       # update tidak menambah key
        k_uji, v_uji = pasangan[-1]
        assert int(r.hget(f"doc:{k_uji}", "label")) == v_uji   # nilai benar-benar berubah
        baris = {"db": db, "operasi": "update", "klien": klien, "ulangan": u,
                 "ops_detik": round(JUMLAH / total), "rata_ms": round(float(np.mean(lat)), 3),
                 "p95_ms": round(float(np.percentile(lat, 95)), 3),
                 "p99_ms": round(float(np.percentile(lat, 99)), 3),
                 "total_detik": round(total, 2),
                 "memori_mb": round(r.info("memory")["used_memory"] / 1024 / 1024, 1),
                 "disk_mb": ""}
        tulis.writerow(baris)
        print(baris)
f.close()
print("Selesai. Hasil di", file_csv)