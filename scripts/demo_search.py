import sys
import time
import numpy as np
import pandas as pd
import redis
from bench_insert_read import muat, PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])

def jalankan(judul, *perintah):
    print(f"\n=== {judul}")
    print(" ", " ".join(str(p) if not isinstance(p, bytes) else "<vektor>" for p in perintah))
    try:
        hasil = r.execute_command(*perintah)
        print(" hasil:", str(hasil)[:300])
        return hasil
    except redis.ResponseError as e:
        print(" ERROR:", e)

data = pd.read_parquet("data/records.parquet").to_dict("records")
vektor = np.load("data/vektor.npy")
query = np.load("data/query.npy")
kunci = np.load("data/kunci.npy")

r.flushall()
muat(r, data, vektor)
print("Data dimuat:", r.dbsize(), "record")

mulai_indeks = time.perf_counter()
jalankan("Buat indeks", "FT.CREATE", "idx", "ON", "HASH", "PREFIX", 1, "doc:", "SCHEMA", "label", "NUMERIC", "panjang", "NUMERIC", "vektor", "VECTOR", "HNSW", 10, "TYPE", "FLOAT32", "DIM", 384, "DISTANCE_METRIC", "COSINE", "M", 16, "EF_CONSTRUCTION", 200)

for _ in range(180):
    info = r.execute_command("FT.INFO", "idx")
    kamus = {(k.decode() if isinstance(k, bytes) else k): v for k, v in zip(info[::2], info[1::2])}
    n = int(kamus.get("num_docs", 0))
    tertunda = str(kamus.get("backfill_in_progress", 0)) not in ("0", "b'0'")
    try:
        terindeks = r.execute_command("FT.SEARCH", "idx", "@label:[-inf +inf]", "LIMIT", 0, 0)[0]
    except redis.ResponseError:
        terindeks = 0
    print(" status indeks:", {"num_docs": n, "backfill": kamus.get("backfill_in_progress"), "numerik_terindeks": terindeks})
    if n == 100000 and not tertunda and terindeks == 100000:
        break
    time.sleep(2)
print(f" indeks siap setelah {time.perf_counter() - mulai_indeks:.1f} detik")

jalankan("Filter label = 1 (3 hasil pertama)", "FT.SEARCH", "idx", "@label:[1 1]", "LIMIT", 0, 3, "RETURN", 2, "label", "panjang")
jalankan("Hitung dokumen dengan panjang 100-200", "FT.SEARCH", "idx", "@panjang:[100 200]", "LIMIT", 0, 0)

q = query[0].tobytes()
hasil = jalankan("KNN top-10 untuk query pertama", "FT.SEARCH", "idx", "*=>[KNN 10 @vektor $q AS jarak]", "PARAMS", 2, "q", q, "RETURN", 1, "jarak", "DIALECT", 2)
jalankan("KNN dengan filter label = 0", "FT.SEARCH", "idx", "@label:[0 0]=>[KNN 10 @vektor $q AS jarak]", "PARAMS", 2, "q", q, "RETURN", 1, "jarak", "DIALECT", 2)

cocok = 0
for i in range(100):
    h = r.execute_command("FT.SEARCH", "idx", "*=>[KNN 10 @vektor $q]", "PARAMS", 2, "q", query[i].tobytes(), "NOCONTENT", "DIALECT", 2)
    ids = {int(k.decode().split(":")[1]) for k in h[1:]}
    cocok += len(ids & set(kunci[i][:10].tolist()))

print(f"\n=== Recall@10 untuk 100 query pertama: {cocok / 1000:.3f}")

jalankan("Agregasi jumlah dokumen per label", "FT.AGGREGATE", "idx", "@label:[-inf +inf]", "LOAD", 1, "@label", "GROUPBY", 1, "@label", "REDUCE", "COUNT", 0, "AS", "jumlah")