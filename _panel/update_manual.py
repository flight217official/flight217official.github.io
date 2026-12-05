"""Claude'un topladığı (otomatik çekilemeyen) rakamları panele işler.
python update_manual.py <değerler.json>
Girdi aynı şemadadır: {"social": {...}, "videos": [...], "stores": [...], "src": [...]}; verilen alanlar bugünün
kaydına eklenir. Düz metin son durum yalnızca bu bilgisayarda tutulur (LOCAL), depoya yalnızca şifreli hali gider.
"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from panel_crypto import store

LOCAL = r"C:/Unity/BhrkcGame-Social/panel_veri/manual_son.json"
os.makedirs(os.path.dirname(LOCAL), exist_ok=True)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))
day = now.strftime("%Y-%m-%d")
cur = json.load(open(LOCAL, encoding="utf-8")) if os.path.exists(LOCAL) else {}
new = json.load(open(sys.argv[1], encoding="utf-8"))
snap = {"social": dict(cur.get("social", {})), "videos": list(cur.get("videos", [])), "stores": list(cur.get("stores", []))}
for p, v in new.get("social", {}).items(): snap["social"][p] = {**snap["social"].get(p, {}), **v}
key = lambda v: v["platform"] + "|" + (v.get("url") or v["title"])
vm = {key(v): v for v in snap["videos"]}
for v in new.get("videos", []): vm[key(v)] = {**vm.get(key(v), {}), **v}
snap["videos"] = list(vm.values())
sk = lambda s: s["game"] + "|" + s["store"] + "|" + s["metric"]
sm = {sk(s): s for s in snap["stores"]}
for s in new.get("stores", []): sm[sk(s)] = s
snap["stores"] = list(sm.values())
snap["src"] = sorted(set(cur.get("src", [])) | set(new.get("src", [])))
snap["t"] = now.isoformat(timespec="minutes")
json.dump(snap, open(LOCAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("yazıldı:", store("manual", day, snap), day)
