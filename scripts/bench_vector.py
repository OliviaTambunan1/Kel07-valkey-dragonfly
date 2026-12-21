import sys, time, csv, os
import numpy as np
import pandas as pd
import redis
from bench_insert_read import muat, PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])
ULANGAN, K = 3, 10

data = pd.read_parquet("data/records.parquet").to_dict("records")
vektor = np.load("data/vektor.npy")
query = np.load("data/query.npy")
kunci = np.load("data/kunci.npy")

r.flushall()
muat(r, data, vektor)
print("Data dimuat:", r.dbsize(), "record")

def mb():
    return r.info("memory")["used_memory"] / 1024 / 1024

def knn(vek):
    return r.execute_command("FT.SEARCH", "idx_v", "*=>[KNN 10 @vektor $q]",
                             "PARAMS", 2, "q", vek.tobytes(), "NOCONTENT", "DIALECT", 2)

def bangun_indeks():
    mulai = time.perf_counter()
    r.execute_command("FT.CREATE", "idx_v", "ON", "HASH", "PREFIX", 1, "doc:", "SCHEMA",
                      "label", "NUMERIC", "vektor", "VECTOR", "HNSW", 10, "TYPE", "FLOAT32",
                      "DIM", 384, "DISTANCE_METRIC", "COSINE", "M", 16, "EF_CONSTRUCTION", 200)
    while True:
        try:
            info = r.execute_command("FT.INFO", "idx_v")
            kamus = {(k.decode() if isinstance(k, bytes) else k): v
                     for k, v in zip(info[::2], info[1::2])}
            tertunda = str(kamus.get("backfill_in_progress", 0)) not in ("0", "b'0'")
            n = r.execute_command("FT.SEARCH", "idx_v", "@label:[-inf +inf]", "LIMIT", 0, 0)[0]
            if int(kamus.get("num_docs", 0)) == 100000 and not tertunda and n == 100000 \
                    and len(knn(query[0])) - 1 >= K:
                break
        except redis.ResponseError:
            pass
        time.sleep(1)
    return time.perf_counter() - mulai

os.makedirs("results", exist_ok=True)
file_csv = "results/vector.csv"
kolom = ["db", "operasi", "klien", "ulangan", "ops_detik", "rata_ms", "p95_ms", "p99_ms",
         "total_detik", "memori_mb", "disk_mb", "recall_at_10", "waktu_indeks_detik",
         "memori_indeks_mb"]
baru = not os.path.exists(file_csv)
f = open(file_csv, "a", newline="")
tulis = csv.DictWriter(f, fieldnames=kolom)
if baru:
    tulis.writeheader()

for u in range(1, ULANGAN + 1):
    if u > 1:
        r.execute_command("FT.DROPINDEX", "idx_v")
        time.sleep(2)
    dasar = mb()
    waktu_indeks = bangun_indeks()
    delta = mb() - dasar
    print(f"Ulangan {u}: indeks siap {waktu_indeks:.1f} detik, +{delta:.1f} MB")

    for i in range(50):                      # pemanasan
        knn(query[i])
    lat, cocok = [], 0
    for i in range(len(query)):
        t = time.perf_counter()
        h = knn(query[i])
        lat.append((time.perf_counter() - t) * 1000)
        ids = {int(k.decode().split(":")[1]) for k in h[1:]}
        cocok += len(ids & set(kunci[i][:K].tolist()))
    total = sum(lat) / 1000
    baris = {"db": db, "operasi": "vector_top10", "klien": 1, "ulangan": u,
             "ops_detik": round(len(query) / total), "rata_ms": round(float(np.mean(lat)), 3),
             "p95_ms": round(float(np.percentile(lat, 95)), 3),
             "p99_ms": round(float(np.percentile(lat, 99)), 3),
             "total_detik": round(total, 2), "memori_mb": round(mb(), 1), "disk_mb": "",
             "recall_at_10": round(cocok / (len(query) * K), 3),
             "waktu_indeks_detik": round(waktu_indeks, 1), "memori_indeks_mb": round(delta, 1)}
    tulis.writerow(baris)
    print(baris)
f.close()
print("Selesai. Hasil di", file_csv)