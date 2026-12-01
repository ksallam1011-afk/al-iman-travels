import requests

r = requests.get(
    "https://api.github.com/repos/zaproxy/zaproxy/releases/latest",
    headers={"User-Agent": "x"},
    timeout=60,
).json()
print(r["tag_name"])
for a in r["assets"]:
    print(f"{a['name']:<48} {a['size'] / 1e6:.0f} MB")
