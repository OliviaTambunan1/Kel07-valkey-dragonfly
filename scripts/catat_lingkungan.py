import sys, os
import redis
from bench_insert_read import PORT

db = sys.argv[1]
r = redis.Redis(port=PORT[db])
os.makedirs("results", exist_ok=True)
jalur = f"results/lingkungan_{db}.txt"
with open(jalur, "w") as f:
    for bagian in ("server", "memory", "persistence"):
        f.write(f"## {bagian}\n")
        try:
            for k, v in r.info(bagian).items():
                f.write(f"{k}: {v}\n")
        except Exception as e:
            f.write(f"(tidak tersedia: {e})\n")
print("Tersimpan:", jalur)