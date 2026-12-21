import glob, os, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = sys.argv[1] if len(sys.argv) > 1 else "results"
frames = []
for f in glob.glob(os.path.join(folder, "*.csv")):
    if os.path.basename(f).startswith("ringkasan"):
        continue
    frames.append(pd.read_csv(f))
semua = pd.concat(frames, ignore_index=True)

angka = [c for c in ["ops_detik", "rata_ms", "p95_ms", "p99_ms", "total_detik", "memori_mb",
                     "disk_mb", "recall_at_10", "waktu_indeks_detik", "memori_indeks_mb"]
         if c in semua.columns]
ringkas = semua.groupby(["operasi", "klien", "db"])[angka].agg(["mean", "std"])
ringkas.columns = [f"{a}_{b}" for a, b in ringkas.columns]
ringkas.round(3).to_csv(os.path.join(folder, "ringkasan_semua.csv"))
print(ringkas.round(3).to_string())

data = semua[semua.operasi != "bangun_indeks"]
for metrik, judul in [("ops_detik", "Throughput (ops/detik)"), ("p95_ms", "Latensi p95 (ms)")]:
    d = data.dropna(subset=[metrik])
    g = d.groupby(["operasi", "klien", "db"])[metrik].agg(["mean", "std"]).reset_index()
    g["label"] = g["operasi"] + " (" + g["klien"].astype(str) + " klien)"
    labels = list(dict.fromkeys(g["label"]))
    x = list(range(len(labels)))
    lebar = 0.38
    fig, ax = plt.subplots(figsize=(max(8, len(labels) * 1.2), 5))
    for i, nama in enumerate(["valkey", "dragonfly"]):
        s = g[g.db == nama].set_index("label").reindex(labels)
        ax.bar([p + (i - 0.5) * lebar for p in x], s["mean"], lebar,
               yerr=s["std"], capsize=3, label=nama)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_yscale("log")
    ax.set_ylabel(judul)
    ax.set_title(judul)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(folder, f"grafik_{metrik}.png"), dpi=150)
print("Grafik tersimpan di", folder)