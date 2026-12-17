"""Encrypt client dashboard data for /client-login.

Each client is one JSON file (see sample.json). Real clients go in tools/clients/private/,
which is never committed (this repo is public). Each file must hold a "code": the access
code you send the client. Make codes long and random: python3 build.py --new-code

The script writes /c/<id>.json, where <id> comes from a hash of the code and the data is
AES-GCM encrypted with a key derived from the code (PBKDF2-SHA256, 250,000 rounds).
Nothing in /c/ shows who the client is, and without the code the file can't be read.
The page in client-login.html does the same steps in the browser.

Usage:
  python3 tools/clients/build.py              # rebuild every client in sample.json + private/
  python3 tools/clients/build.py --new-code   # print a fresh access code
"""
import base64, glob, hashlib, json, os, re, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "c")
ROUNDS = 250_000
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I


def norm(code):
    return re.sub(r"[^A-Z0-9]", "", code.upper())


def client_id(code):
    return hashlib.sha256(("pds-client:" + norm(code)).encode()).hexdigest()[:24]


def encrypt(code, data):
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ROUNDS).derive(norm(code).encode())
    ct = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    return {"v": 1, "rounds": ROUNDS, "salt": b(salt), "iv": b(iv), "ct": b(ct)}


def new_code():
    return "-".join("".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(4))


def main():
    if "--new-code" in sys.argv:
        print(new_code()); return
    os.makedirs(OUT, exist_ok=True)
    files = [os.path.join(HERE, "sample.json")] + sorted(glob.glob(os.path.join(HERE, "private", "*.json")))
    keep = set()
    for f in files:
        data = json.load(open(f, encoding="utf-8"))
        code = data.pop("code")
        if not data.get("sample") and len(norm(code)) < 14:
            sys.exit(f"{os.path.basename(f)}: access code too short, use --new-code")
        cid = client_id(code)
        keep.add(cid + ".json")
        json.dump(encrypt(code, data), open(os.path.join(OUT, cid + ".json"), "w"))
        print(f"{data['client']['business']:<32} -> /c/{cid}.json")
    # Only with --prune: a fresh clone has no private/ folder, so pruning there would delete real clients.
    if "--prune" in sys.argv:
        for old in os.listdir(OUT):
            if old.endswith(".json") and old not in keep:
                os.remove(os.path.join(OUT, old)); print("removed", old)


if __name__ == "__main__":
    main()
