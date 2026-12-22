import os
import sys
import pandas as pd

METRIK = [
    ("ops_detik_mean", "ops_detik"),
    ("rata_ms_mean", "rata_ms"),
    ("p95_ms_mean", "p95_ms"),
    ("total_detik_mean", "total_detik"),
    ("memori_mb_mean", "memori_mb"),
    ("disk_mb_mean", "disk_mb"),
    ("recall_at_10_mean", "recall_at_10"),
    ("waktu_indeks_detik_mean", "waktu_indeks_detik"),
    ("memori_indeks_mb_mean", "memori_indeks_mb"),
]


def main():
    path_utama = sys.argv[1] if len(sys.argv) > 1 else os.path.join("results", "ringkasan_semua.csv")
    path_verif = sys.argv[2] if len(sys.argv) > 2 else os.path.join("verifikasi", "ringkasan_semua.csv")
    path_out = sys.argv[3] if len(sys.argv) > 3 else os.path.join("verifikasi", "perbandingan_ringkasan.csv")

    utama = pd.read_csv(path_utama)
    verif = pd.read_csv(path_verif)

    kunci = ["operasi", "klien", "db"]
    gabung = utama.merge(verif, on=kunci, suffixes=("_olivia", "_artha"), how="outer")

    baris = []
    for _, r in gabung.iterrows():
        for kol, nama in METRIK:
            v_o = r.get(f"{kol}_olivia")
            v_a = r.get(f"{kol}_artha")
            if pd.isna(v_o) and pd.isna(v_a):
                continue
            selisih = None
            persen = None
            if pd.notna(v_o) and pd.notna(v_a):
                selisih = round(float(v_a) - float(v_o), 3)
                if float(v_o) != 0:
                    persen = round((float(v_a) - float(v_o)) / float(v_o) * 100, 1)
            baris.append(dict(
                operasi=r["operasi"],
                klien=int(r["klien"]),
                db=r["db"],
                metrik=nama,
                olivia=round(float(v_o), 3) if pd.notna(v_o) else "",
                artha=round(float(v_a), 3) if pd.notna(v_a) else "",
                selisih=selisih if selisih is not None else "",
                selisih_persen=persen if persen is not None else "",
            ))

    hasil = pd.DataFrame(baris)
    os.makedirs(os.path.dirname(path_out) or ".", exist_ok=True)
    hasil.to_csv(path_out, index=False)

    print(f"Tersimpan: {path_out} ({len(hasil)} baris)")
    print("\nRingkasan metrik non-CPU (memori, disk, recall@10):")
    stabil = hasil[hasil["metrik"].isin(["memori_mb", "memori_indeks_mb", "disk_mb", "recall_at_10"])]
    print(stabil.to_string(index=False))


if __name__ == "__main__":
    main()
