#!/usr/bin/env python3
"""Verify expected IDR prices are shipped to live murahga product pages.

Usage: verify_prices.py MG-ABC12=129900 MG-DEF34="Rp 595.754" ...
       verify_prices.py --base https://murahga.dimasbaguspm.dev CODE=PRICE ...
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_BASE = "https://murahga.dimasbaguspm.dev"


def parse_price(raw: str) -> int:
    digits = "".join(ch for ch in raw if ch.isdigit())
    if not digits:
        raise ValueError(f"invalid price: {raw!r}")
    value = int(digits)
    if value <= 0:
        raise ValueError(f"invalid price: {raw!r}")
    return value


def format_idr(value: int) -> str:
    return "Rp" + f"{value:,}".replace(",", ".")


def fetch(url: str, timeout: float = 20) -> tuple[int, str, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": "murahga-verify-prices/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return res.status, res.headers.get("content-type", ""), res.read()
    except urllib.error.HTTPError as err:
        return err.code, err.headers.get("content-type", ""), err.read()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=DEFAULT_BASE)
    parser.add_argument("pairs", nargs="*", help="CODE=PRICE pairs")
    args = parser.parse_args()
    base = args.base.rstrip("/")
    pairs: list[tuple[str, int]] = []
    for raw in args.pairs:
        if "=" not in raw:
            print(f"FAIL bad pair {raw!r}; expected CODE=PRICE", file=sys.stderr)
            return 2
        code, price_raw = raw.split("=", 1)
        try:
            pairs.append((code.strip().upper(), parse_price(price_raw)))
        except ValueError as err:
            print(f"FAIL {code}: {err}", file=sys.stderr)
            return 2
    if not pairs:
        print("usage: verify_prices.py CODE=PRICE ...", file=sys.stderr)
        return 2

    status, _, body = fetch(f"{base}/api/health")
    if status != 200:
        print(f"FAIL health HTTP {status}")
        return 1
    health = json.loads(body)
    if not health.get("ok") or health.get("lastError") is not None:
        print(f"FAIL health {health}")
        return 1

    failures = 0
    for code, price in pairs:
        expected = format_idr(price)
        status, _, body = fetch(f"{base}/p/{code}")
        text = body.decode("utf-8", "ignore")
        if status != 200:
            print(f"FAIL {code}: product HTTP {status}")
            failures += 1
            continue
        if expected not in text:
            print(f"FAIL {code}: {expected} not found on /p/{code}")
            failures += 1
            continue
        if f"<title>" not in text or expected not in text.split("<title>", 1)[1].split("</title>", 1)[0]:
            print(f"FAIL {code}: {expected} not in product title")
            failures += 1
            continue
        print(f"OK {code} {expected}")
    print(f"checked {len(pairs)} SKU(s), {failures} mismatch(es); items={health.get('items')}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
