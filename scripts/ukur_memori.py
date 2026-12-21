import sys, time, os
import numpy as np
import pandas as pd
import redis
from bench_insert_read import muat, PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])
data = pd.read_parquet("data/records.parquet").to_dict("records")
vektor = np.load("data/vektor.npy")

def mem():
    i = r.info("memory")
    return round(i["used_memory"] / 1048576, 1), round(i.get("used_memory_rss", 0) / 1048576, 1)

r.flushall()
time.sleep(2)
tahap = {"1_kosong": mem()}
muat(r, data, vektor)
time.sleep(2)
tahap["2_data_dimuat"] = mem()

r.execute_command("FT.CREATE", "idx", "ON", "HASH", "PREFIX", 1, "doc:", "SCHEMA",
                  "label", "NUMERIC", "panjang", "NUMERIC", "vektor", "VECTOR", "HNSW", 10,
                  "TYPE", "FLOAT32", "DIM", 384, "DISTANCE_METRIC", "COSINE",
                  "M", 16, "EF_CONSTRUCTION", 200)
while True:
    try:
        info = r.execute_command("FT.INFO", "idx")
        kamus = {(k.decode() if isinstance(k, bytes) else k): v
                 for k, v in zip(info[::2], info[1::2])}
        tertunda = str(kamus.get("backfill_in_progress", 0)) not in ("0", "b'0'")
        n = r.execute_command("FT.SEARCH", "idx", "@label:[-inf +inf]", "LIMIT", 0, 0)[0]
        if int(kamus.get("num_docs", 0)) == 100000 and not tertunda and n == 100000:
            break
    except redis.ResponseError:
        pass
    time.sleep(1)
time.sleep(3)
tahap["3_indeks_siap"] = mem()

os.makedirs("results", exist_ok=True)
with open(f"results/memori_{db}.txt", "w") as f:
    f.write("tahap, used_memory_mb, rss_mb\n")
    for k, (a, b) in tahap.items():
        f.write(f"{k}, {a}, {b}\n")
        print(f"{k}: used_memory={a} MB, rss={b} MB")