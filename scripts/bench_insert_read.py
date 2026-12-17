import csv, os, subprocess, sys, time
import multiprocessing as mp
import numpy as np
import pandas as pd
import redis

PORT = {"valkey": 6379, "dragonfly": 6380}
ULANGAN, JUMLAH_BACA, BATCH = 3, 50_000, 1000

def ringkas(lat):
    ms = np.array(lat) * 1000
    return round(ms.mean(), 3), round(np.percentile(ms, 95), 3), round(np.percentile(ms, 99), 3)

def muat(r, data, vektor):
    lat, mulai = [], time.perf_counter()
    for i in range(0, len(data), BATCH):
        p = r.pipeline(transaction=False)
        for j, d in enumerate(data[i:i+BATCH], start=i):
            p.hset(f"doc:{j}", mapping={"text": d["text"], "label": int(d["label"]),
                   "panjang": int(d["panjang"]), "vektor": vektor[j].tobytes()})
        t = time.perf_counter()
        p.execute()
        lat.append(time.perf_counter() - t)
    return time.perf_counter() - mulai, lat

def siap(b):
    global barrier
    barrier = b

def baca(args):
    port, ids = args
    r = redis.Redis(port=port)
    for i in ids[:200]:          # pemanasan, tidak dihitung
        r.hgetall(f"doc:{i}")
    barrier.wait()               # semua klien mulai bersamaan
    lat, mulai = [], time.time()
    for i in ids:
        t = time.perf_counter()
        hasil = r.hgetall(f"doc:{i}")
        lat.append(time.perf_counter() - t)
        assert hasil, f"doc:{i} tidak ditemukan"
    return mulai, time.time(), lat

def catat(baris):
    baru = not os.path.exists("results/insert_read.csv")
    with open("results/insert_read.csv", "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=baris.keys())
        if baru:
            w.writeheader()
        w.writerow(baris)
    print(baris)

def ukuran_disk(db, r):
    exec_db = ["docker", "compose", "--profile", db, "exec", "-T", db, "sh", "-c"]
    subprocess.run(exec_db + ["rm -f /data/*"], check=True)   # hapus snapshot lama
    r.save()
    out = subprocess.run(exec_db + ["du -sk /data"], capture_output=True, text=True, check=True)
    return round(int(out.stdout.split()[0]) / 1024, 1)

def main():
    db = sys.argv[1]
    port = PORT[db]
    r = redis.Redis(port=port)
    if db == "valkey":
        r.config_set("save", "")     # matikan snapshot otomatis selama uji
    data = pd.read_parquet("data/records.parquet").to_dict("records")
    vektor = np.load("data/vektor.npy")
    os.makedirs("results", exist_ok=True)

    for ulangan in range(1, ULANGAN + 1):
        r.flushall()
        total, lat = muat(r, data, vektor)
        assert r.dbsize() == len(data), "jumlah record tidak sesuai"
        memori = round(r.info("memory")["used_memory"] / 1024**2, 1)
        disk = ukuran_disk(db, r)
        rata, p95, p99 = ringkas(lat)
        catat(dict(db=db, operasi="bulk_insert", klien=1, ulangan=ulangan,
                   ops_detik=round(len(data) / total), rata_ms=rata, p95_ms=p95, p99_ms=p99,
                   total_detik=round(total, 2), memori_mb=memori, disk_mb=disk))

        for klien in (1, 8):
            acak = np.random.default_rng(ulangan).integers(0, len(data), JUMLAH_BACA)
            barrier = mp.Barrier(klien)
            with mp.Pool(klien, initializer=siap, initargs=(barrier,)) as pool:
                hasil = pool.map(baca, [(port, x.tolist()) for x in np.array_split(acak, klien)], chunksize=1)
            total = max(h[1] for h in hasil) - min(h[0] for h in hasil)
            lat = [x for h in hasil for x in h[2]]
            np.save(f"results/lat_{db}_read_{klien}klien_{ulangan}.npy", np.array(lat))
            rata, p95, p99 = ringkas(lat)
            catat(dict(db=db, operasi="read", klien=klien, ulangan=ulangan,
                       ops_detik=round(JUMLAH_BACA / total), rata_ms=rata, p95_ms=p95, p99_ms=p99,
                       total_detik=round(total, 2), memori_mb=memori, disk_mb=""))

if __name__ == "__main__":
    main()