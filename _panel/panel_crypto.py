"""BHRKC Game takip paneli - şifreleme yardımcıları.

Veriler herkese açık depoda yalnızca şifreli durur:
  * Her anlık görüntü rastgele bir AES-256-GCM anahtarıyla şifrelenir; bu anahtar RSA-OAEP açık anahtarıyla sarılır.
    (Toplayıcıların gizli bir şeye ihtiyacı yoktur, yalnızca açık anahtar gerekir.)
  * RSA özel anahtarı panel şifresinden türetilen anahtarla (PBKDF2-SHA256) AES-GCM ile şifrelenip
    panel/key.json'da durur. Tarayıcı şifreyi alır -> özel anahtarı çözer -> anlık görüntüleri çözer.
"""
import base64, json, os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PUBLIC_KEY = os.path.join(HERE, "public_key.pem")

b64 = lambda b: base64.b64encode(b).decode()


def seal(obj):
    """JSON nesnesini açık anahtarla şifreler -> {k, iv, ct} (base64)."""
    pub = serialization.load_pem_public_key(open(PUBLIC_KEY, "rb").read())
    key = AESGCM.generate_key(bit_length=256); iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(), None)
    wrapped = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return {"k": b64(wrapped), "iv": b64(iv), "ct": b64(ct)}


def store(name, day, snapshot, keep_days=400):
    """panel/<name>.json içinde o günün kaydını (şifreli) yazar/değiştirir; tarih anahtarı düz metindir."""
    path = os.path.join(SITE, "panel", name + ".json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    data[day] = seal(snapshot)
    for old in sorted(data)[:-keep_days]: del data[old]
    json.dump(dict(sorted(data.items())), open(path, "w", encoding="utf-8"), indent=0)
    return path
