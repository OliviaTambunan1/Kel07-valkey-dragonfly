import pandas as pd, os

for f in ["results/filter_agregasi.csv", "results/update.csv", "results/vector.csv"]:
    if not os.path.exists(f):
        continue
    df = pd.read_csv(f)
    sisa = df[df["db"] != "valkey"]
    sisa.to_csv(f, index=False)
    print(f, "-> baris dragonfly tersisa:", len(sisa))