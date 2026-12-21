import os, shutil, glob, time

arsip = f"results/arsip_sebelum_fix_persistensi_{time.strftime('%Y%m%d_%H%M%S')}"
os.makedirs(arsip, exist_ok=True)

pola = [
    "filter_agregasi.csv", "update.csv", "vector.csv",
    "crosscheck_valkey_1juta.txt", "crosscheck_valkey.txt",
    "memori_valkey.txt", "lingkungan_valkey.txt",
    "lat_valkey_read_*.npy",
]

pindah = []
for p in pola:
    for f in glob.glob(f"results/{p}"):
        tujuan = os.path.join(arsip, os.path.basename(f))
        shutil.move(f, tujuan)
        pindah.append(f)

print(f"Dipindah {len(pindah)} file ke {arsip}:")
for f in pindah:
    print(" -", f)
if not pindah:
    print("Tidak ada file yang cocok. Cek apakah sudah dijalankan sebelumnya.")