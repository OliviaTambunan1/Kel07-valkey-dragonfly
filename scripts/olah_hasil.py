import glob, sys
import matplotlib.pyplot as plt
import pandas as pd

folder = sys.argv[1]
df = pd.concat(pd.read_csv(f) for f in glob.glob(f"{folder}/*.csv")
               if not f.endswith("ringkasan.csv"))
kolom = ["ops_detik", "rata_ms", "p95_ms", "p99_ms", "total_detik", "memori_mb"]
ringkas = df.groupby(["operasi", "klien", "db"])[kolom].agg(["mean", "std"]).round(3)
ringkas.to_csv(f"{folder}/ringkasan.csv")
print(ringkas[["ops_detik", "p95_ms"]])

for metrik, label in [("ops_detik", "Operasi per detik"), ("p95_ms", "Latensi p95 (ms)")]:
    for (operasi, klien), g in df.groupby(["operasi", "klien"]):
        s = g.groupby("db")[metrik].agg(["mean", "std"])
        plt.figure(figsize=(5, 3.5))
        plt.bar(s.index, s["mean"], yerr=s["std"], capsize=6)
        plt.ylabel(label)
        plt.title(f"{operasi}, {klien} klien")
        plt.tight_layout()
        plt.savefig(f"{folder}/{metrik}_{operasi}_{klien}klien.png", dpi=200)
        plt.close()