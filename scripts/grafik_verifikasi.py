import os
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

URUTAN = [
    ("bulk_insert", 1, "bulk_insert\n(1 klien)"),
    ("read", 1, "read\n(1 klien)"),
    ("read", 8, "read\n(8 klien)"),
    ("filter_label", 1, "filter_label\n(1 klien)"),
    ("filter_panjang", 1, "filter_panjang\n(1 klien)"),
    ("agregasi", 1, "agregasi\n(1 klien)"),
    ("update", 1, "update\n(1 klien)"),
    ("update", 8, "update\n(8 klien)"),
    ("vector_top10", 1, "vector_top10\n(1 klien)"),
]


def buat_grafik_throughput(df, folder_out):
    ops = df[df["metrik"] == "ops_detik"].copy()
    ops["olivia"] = pd.to_numeric(ops["olivia"])
    ops["artha"] = pd.to_numeric(ops["artha"])

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), sharey=True)
    x = list(range(len(URUTAN)))
    lebar = 0.36
    labels = [u[2] for u in URUTAN]

    for ax, db, judul in zip(axes, ["valkey", "dragonfly"], ["Valkey", "DragonflyDB"]):
        sub = ops[ops["db"] == db].set_index(["operasi", "klien"])
        val_o = [sub.loc[(o, k), "olivia"] for o, k, _ in URUTAN]
        val_a = [sub.loc[(o, k), "artha"] for o, k, _ in URUTAN]

        ax.bar([i - lebar / 2 for i in x], val_o, lebar, label="Olivia (results/)")
        ax.bar([i + lebar / 2 for i in x], val_a, lebar, label="Artha (verifikasi/)")
        ax.set_yscale("log")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=8.5)
        ax.set_title(f"Throughput {judul} — Olivia vs Artha")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend()

    axes[0].set_ylabel("Throughput (ops/detik, skala log)")
    fig.suptitle("Perbandingan Throughput Lintas Laptop (100.000 Record)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    out = os.path.join(folder_out, "grafik_perbandingan_laptop.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Tersimpan:", out)


def buat_grafik_konsistensi(df, folder_out):
    target = [
        ("vector_top10", "memori_mb", "Memori Puncak\n(indeks vektor siap)"),
        ("vector_top10", "memori_indeks_mb", "Overhead Memori\nIndeks Vektor"),
        ("bulk_insert", "disk_mb", "Ukuran Snapshot\nDisk"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    x = list(range(len(target)))
    lebar = 0.34
    labels = [t[2] for t in target]

    for ax, db, judul in zip(axes, ["valkey", "dragonfly"], ["Valkey", "DragonflyDB"]):
        val_o, val_a = [], []
        for op, metrik, _ in target:
            baris = df[(df["operasi"] == op) & (df["metrik"] == metrik) & (df["db"] == db)].iloc[0]
            val_o.append(float(baris["olivia"]))
            val_a.append(float(baris["artha"]))

        b1 = ax.bar([i - lebar / 2 for i in x], val_o, lebar, label="Olivia (results/)")
        b2 = ax.bar([i + lebar / 2 for i in x], val_a, lebar, label="Artha (verifikasi/)")
        ax.bar_label(b1, fmt="%.1f", fontsize=8, padding=2)
        ax.bar_label(b2, fmt="%.1f", fontsize=8, padding=2)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_title(judul)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend()

    axes[0].set_ylabel("Ukuran (MB)")
    fig.suptitle("Konsistensi Memori dan Disk Lintas Laptop", fontsize=12, fontweight="bold")
    fig.tight_layout()
    out = os.path.join(folder_out, "grafik_konsistensi_memori_disk.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Tersimpan:", out)


def main():
    path_csv = sys.argv[1] if len(sys.argv) > 1 else os.path.join("verifikasi", "perbandingan_ringkasan.csv")
    folder_out = sys.argv[2] if len(sys.argv) > 2 else "verifikasi"
    df = pd.read_csv(path_csv)
    os.makedirs(folder_out, exist_ok=True)
    buat_grafik_throughput(df, folder_out)
    buat_grafik_konsistensi(df, folder_out)


if __name__ == "__main__":
    main()
