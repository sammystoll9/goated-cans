import json, subprocess, sys, os, collections

DATA = sys.argv[1]
os.makedirs(DATA, exist_ok=True)
for site in sys.argv[2:]:
    out = os.path.join(DATA, site + ".json")
    prods = []
    for page in (1, 2, 3, 4):
        r = subprocess.run(["curl", "-sS", "-L", "-m", "40", "https://" + site + "/products.json?limit=250&page=%d" % page], capture_output=True, text=True)
        try:
            chunk = json.loads(r.stdout)["products"]
        except Exception:
            break
        if not chunk:
            break
        prods += chunk
    json.dump(prods, open(out, "w"))
    types = collections.Counter(p.get("product_type", "") for p in prods)
    print("==", site, len(prods), "products; types:", dict(types.most_common(12)))
