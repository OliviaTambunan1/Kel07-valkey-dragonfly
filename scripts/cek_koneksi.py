import sys
import redis

r = redis.Redis(port=int(sys.argv[1]), decode_responses=True)
info = r.info("server")
print("PING:", r.ping())
print("Versi:", info.get("dragonfly_version") or info.get("valkey_version"))
r.set("tes", "halo")
print("GET:", r.get("tes"))
print("Index search:", r.execute_command("FT._LIST"))