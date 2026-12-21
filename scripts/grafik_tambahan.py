import glob, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = "results"
frames = [pd.read_csv(f) for f in glob.glob(f"{folder}/*.csv")
          if not os.path.basename(f).startswith("ringkasan")]
semua = pd.concat(frames, ignore_index=True)

# Grafik memori per database (ambil titik tertinggi tiap operasi, mewakili puncak pemakaian)
if "memori_mb" in semua.columns:
    m = semua.dropna(subset=["memori_mb"]).groupby(["db"])["memori_mb"].max().reset_index()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(m["db"], m["memori_mb"], color=["#4C72B0", "#DD8452"])
    ax.set_ylabel("Memori puncak (MB)")
    ax.set_title("Pemakaian memori puncak (used_memory)")
    fig.tight_layout()
    fig.savefig(f"{folder}/grafik_memori.png", dpi=150)
    print(m)

# Grafik ukuran disk setelah bulk insert
if "disk_mb" in semua.columns:
    d = semua.dropna(subset=["disk_mb"])
    d = d[d["disk_mb"] != ""]
    if not d.empty:
        d["disk_mb"] = d["disk_mb"].astype(float)
        g = d.groupby("db")["disk_mb"].mean().reset_index()
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.bar(g["db"], g["disk_mb"], color=["#4C72B0", "#DD8452"])
        ax.set_ylabel("Ukuran disk (MB)")
        ax.set_title("Ukuran penyimpanan setelah bulk insert")
        fig.tight_layout()
        fig.savefig(f"{folder}/grafik_disk.png", dpi=150)
        print(g)

print("Grafik tersimpan di", folder)