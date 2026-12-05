"""Tek seferlik: RSA anahtar çifti üretir, özel anahtarı panel şifresiyle şifreleyip panel/key.json'a yazar.
python setup_keys.py "<panel şifresi>"     (şifre hiçbir dosyaya yazılmaz)
Şifreyi değiştirmek için aynı komut yeniden çalıştırılır: yeni anahtar çifti + eski veriler okunamaz hale gelir.
"""
import base64, json, os, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(HERE)
ITER = 310000
password = sys.argv[1].encode()
priv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
open(os.path.join(HERE, "public_key.pem"), "wb").write(priv.public_key().public_bytes(
    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
pkcs8 = priv.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
salt, iv = os.urandom(16), os.urandom(12)
kek = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password)
ct = AESGCM(kek).encrypt(iv, pkcs8, None)
b64 = lambda b: base64.b64encode(b).decode()
os.makedirs(os.path.join(SITE, "panel"), exist_ok=True)
json.dump({"v": 1, "kdf": "PBKDF2-SHA256", "iter": ITER, "salt": b64(salt), "iv": b64(iv), "ct": b64(ct)},
          open(os.path.join(SITE, "panel", "key.json"), "w"), indent=1)
for f in ("auto.json", "manual.json"):  # old snapshots can no longer be read with a new key
    p = os.path.join(SITE, "panel", f)
    if os.path.exists(p): os.remove(p)
print("ok: public_key.pem + panel/key.json")
