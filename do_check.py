#!/usr/bin/env python3
"""
Cek limit droplet akun DigitalOcean (10 atau 3) hanya dengan API token.

Pemakaian:
  python do_check.py TOKEN1 TOKEN2 ...
  python do_check.py -f tokens.txt        # satu token per baris
  python do_check.py -f tokens.txt -o hasil.csv
  DO_TOKEN=xxxx python do_check.py

Hanya memakai library bawaan Python (tanpa pip install).
Token cukup dengan scope read.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.digitalocean.com/v2"


def call(path, token):
    req = urllib.request.Request(
        API + path,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def check(token):
    masked = token[:6] + "..." + token[-4:] if len(token) > 12 else token
    row = {"token": masked, "email": "", "status": "", "limit": "", "droplets": "", "kategori": "", "error": ""}
    try:
        acc = call("/account", token)["account"]
        limit = acc.get("droplet_limit")
        row.update(
            email=acc.get("email", ""),
            status=acc.get("status", ""),
            limit=limit,
        )
        if limit == 3:
            row["kategori"] = "3 DROPLETS"
        elif limit == 10:
            row["kategori"] = "10 DROPLETS"
        else:
            row["kategori"] = f"LAINNYA ({limit})"
        # jumlah droplet yang sedang berjalan (opsional)
        try:
            row["droplets"] = call("/droplets?per_page=1", token).get("meta", {}).get("total", "")
        except Exception:
            pass
    except urllib.error.HTTPError as e:
        row["error"] = {401: "token tidak valid / dicabut", 429: "rate limit"}.get(e.code, f"HTTP {e.code}")
    except Exception as e:
        row["error"] = str(e)
    return row


def main():
    ap = argparse.ArgumentParser(description="Cek droplet limit DigitalOcean via API token")
    ap.add_argument("tokens", nargs="*", help="API token")
    ap.add_argument("-f", "--file", help="file berisi token, satu per baris")
    ap.add_argument("-o", "--out", help="simpan hasil ke CSV")
    ap.add_argument("-t", "--threads", type=int, default=5)
    a = ap.parse_args()

    tokens = list(a.tokens)
    if os.environ.get("DO_TOKEN"):
        tokens.append(os.environ["DO_TOKEN"].strip())
    if a.file:
        with open(a.file) as f:
            tokens += [l.strip() for l in f if l.strip() and not l.startswith("#")]
    tokens = list(dict.fromkeys(tokens))
    if not tokens:
        ap.error("berikan minimal satu token")

    with ThreadPoolExecutor(max_workers=a.threads) as ex:
        rows = list(ex.map(check, tokens))

    print(f"{'TOKEN':<16}{'KATEGORI':<16}{'LIMIT':<7}{'AKTIF':<7}{'STATUS':<10}EMAIL / ERROR")
    print("-" * 80)
    for r in rows:
        print(f"{r['token']:<16}{r['kategori'] or '-':<16}{str(r['limit']):<7}{str(r['droplets']):<7}{r['status']:<10}{r['error'] or r['email']}")

    if a.out:
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
        print(f"\nTersimpan: {a.out}")


if __name__ == "__main__":
    sys.exit(main())
