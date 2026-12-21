import redis

r = redis.Redis(port=6380)
print("doc:0 label:", r.hget("doc:0", "label"), "panjang:", r.hget("doc:0", "panjang"))

coba = [
    ["FT.SEARCH", "idx", "@label:[1 1]", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "@label:[1 1]", "NOCONTENT", "LIMIT", 0, 3],
    ["FT.SEARCH", "idx", "@label:[1 1]", "DIALECT", 2, "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "@label:[0 3]", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "@label:[-inf +inf]", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "@label:[(0 +inf]", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "@panjang:[100 +inf]", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "*", "LIMIT", 0, 0],
    ["FT.SEARCH", "idx", "*", "FILTER", "label", 1, 1, "LIMIT", 0, 0],
    ["FT.AGGREGATE", "idx", "@label:[1 1]", "LOAD", 1, "@label",
     "GROUPBY", 1, "@label", "REDUCE", "COUNT", 0, "AS", "jumlah"],
    ["FT.INFO", "idx"],
]
for c in coba:
    print("\n", " ".join(map(str, c)))
    try:
        print("   hasil:", str(r.execute_command(*c))[:400])
    except redis.ResponseError as e:
        print("   ERROR:", e)