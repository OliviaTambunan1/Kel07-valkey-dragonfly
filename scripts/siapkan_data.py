import numpy as np
import os
os.makedirs("data", exist_ok=True)
from datasets import load_dataset
from sentence_transformers import SentenceTransformer

# Ambil data; seed tetap agar hasilnya bisa diulang
ds = load_dataset("fancyzhx/ag_news")
data = ds["train"].shuffle(seed=42).select(range(100_000)).to_pandas()
query = ds["test"].shuffle(seed=42).select(range(1_000)).to_pandas()
data["panjang"] = data["text"].str.len()   # untuk filter/agregasi

# Ubah teks menjadi vektor berpanjang 1
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
def embed(teks):
    return model.encode(teks.tolist(), batch_size=64,
                        normalize_embeddings=True,
                        show_progress_bar=True).astype("float32")
v_data, v_query = embed(data["text"]), embed(query["text"])

# Kunci jawaban: 10 tetangga terdekat secara eksak
kunci = []
for i in range(0, len(v_query), 100):
    skor = v_query[i:i+100] @ v_data.T
    kunci.append(np.argsort(-skor, axis=1)[:, :10])

data.to_parquet("data/records.parquet")
np.save("data/vektor.npy", v_data)
np.save("data/query.npy", v_query)
np.save("data/kunci.npy", np.vstack(kunci))
print(data.shape, v_data.shape, v_query.shape)