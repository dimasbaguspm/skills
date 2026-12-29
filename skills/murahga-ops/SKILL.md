---
name: murahga-ops
description: Perform catalog operations for murahga? in production — add a new SKU, enter today's WIB prices, update or archive/restore a SKU, and validate the record and its live public pages. Use for murahga console work, daily price entry, SKU onboarding, or fixing bad SKU data.
---

# murahga ops

Production: `https://murahga.dimasbaguspm.dev` · Console: `/console` · Timezone: **WIB (UTC+7, fixed)**.

## Ground rules

- Do catalog writes through the `/console` forms; every successful console write refreshes the public snapshot immediately. Never edit production SQLite directly and never bypass auth.
- If `/console` shows the login page, stop and ask the user to sign in with an allowed Google account. Never ask for credentials or reuse someone else's session.
- "Today" means WIB: `TZ=Asia/Jakarta date +%F`. Never enter a future date.
- Never invent a price, product URL, or image URL. Ask for the missing value; use an existing category when obvious, or create one inline only when the user agrees.
- **Price basis:** stored prices are the Shopee **app** price the user supplies (after app vouchers/discounts). The Shopee public/affiliate web page normally shows a higher base price (often a flat Rp20.000 or 2–20% higher). Never replace an app price with the public web price unless the user explicitly asks. Use the public page for product identity and as an upper bound: stored must be ≤ public; stored > public needs confirmation.
- **Price validation ownership:** the user may validate prices themselves. When they say prices are handled, do not scrape Shopee or change prices; perform only the requested SKU edits and confirm the save.
- SKU code is immutable after creation. Archive hides a SKU without deleting price history or collection references; restore brings it back.
- Validate after every write and report the SKU code, price, and resulting status badge.

## Add a new SKU

1. Open `/console/skus/new`.
2. Fill the form (`SkuForm`):
   - **Link asli produk** (required): public product page, `http(s)` URL.
   - **Link affiliate (opsional)**: only when the user supplied one.
   - **Link gambar** (required): direct image URL, preview must load (no "Preview gagal dimuat").
   - **Nama barang** (required, max 140 characters).
   - **Kode Produk (opsional)**: leave blank to auto-generate `MG-XXXXX` from name/link. Custom codes must match `^[A-Z0-9][A-Z0-9-]{2,15}$` (3–16 chars, uppercase; unique across active + archived SKUs).
   - **Kategori** (required): pick an existing category, or open **Tambah kategori baru** and enter **Nama kategori baru** to create one inline (icon auto-picked).
   - **Tag Studio (pisahkan koma)**: optional; comma/semicolon/pipe-separated tags are slugified.
   - **Tampilkan sebagai unggulan**: check only when the user asks.
   - **Harga hari ini (opsional)**: optional initial price for today WIB; accepts `Rp 129.900` or digits. Otherwise collect it in the next section.
3. Submit **Simpan barang**. Success redirects to `/console/skus/<CODE>?saved=1`; capture `<CODE>` from the URL or the cyan code badge.
4. Run the validation checklist below.

## Add today's harga

1. Compute the target date (default WIB today; past dates allowed, future blocked).
2. Open `/console/prices?date=YYYY-MM-DD&filter=todo`. Add `&q=<name-or-code>` or `&category=<slug>` to narrow. To jump straight to one SKU, open `/console/prices?date=YYYY-MM-DD&sku=<CODE>` or use **Isi harga** from `/console/skus/<CODE>`.
3. Enter the price as a positive integer in IDR; `Rp 1.299.000` and `1299000` parse the same. Upsert is per `(code, date)`, so re-saving overwrites that day's price.
4. Save:
   - **Mobile wizard**: one SKU at a time. Type the price and press **Simpan & Lanjut**; **Harga sama** copies the previous price when one exists; **Kembali** steps back. Completion sets `done=1`.
   - **Desktop table**: fill the `Harga <CODE> <name>` inputs (use **Sama** per row to copy the previous price) and press **Simpan semua**.
5. A large price jump shows a warning. Only continue if the user or source confirms the new price; never dismiss it silently.
6. Re-open `filter=todo` and confirm the SKU is no longer listed (or report what is still missing).
7. **Confirm the saved price is shipped to the SKU.** Do not report success from the save notice alone:
   - Console: `/console/skus/<CODE>` must show `Hari ini: Rp...` matching what you entered (or `/console/prices?date=YYYY-MM-DD&sku=<CODE>` shows the saved value).
   - Public: `/p/<CODE>` title and body must contain that exact formatted price (`Rp595.754`). Run the bundled check for one or all changed SKUs:

```sh
python3 <skill-dir>/scripts/verify_prices.py MG-XXXXX=129900 MG-YYYYY="Rp 595.754"
```

   It fetches `/api/health` and every `/p/<CODE>`, fails on any mismatch, and exits non-zero. If the public page disagrees, wait a moment and re-check `/api/health` (`lastFetchedAt` should advance after console saves); do not claim the price shipped until the check passes.

## Update affiliate link

When the user supplies one or more `CODE <affiliate-url>` pairs (usually `https://s.shopee.co.id/...`):

1. Reject anything that is not an `http(s)` URL or whose code does not exist; confirm unknown codes with the user.
2. Open `/console/skus/<CODE>`, set **Link affiliate (opsional)** to the exact URL, leave all other fields (especially prices) untouched, and submit **Simpan perubahan**.
3. Confirm the success notice and verify the public `/p/<CODE>` CTA **Cek harga di toko** points to the affiliate URL.
4. Do not change prices or run price validation unless the user asks.

## Update, archive, or restore a SKU

1. Open `/console/skus`, search, or go directly to `/console/skus/<CODE>`.
2. **Edit metadata**: change name, image/public/affiliate links, category, Studio tags, or featured flag, then submit **Simpan perubahan**. The code field is read-only by design. Prices are not edited here — use **Isi harga** / `/console/prices`.
3. **Archive**: click **Arsipkan** and confirm. The SKU disappears from public pages, search, sitemap, Studio, and collections, while price history and memberships stay stored. Public `/p/<CODE>` and OG return 404.
4. **Restore**: click **Pulihkan** and confirm. The public page returns and the SKU reappears normally.
5. Run the validation checklist below for the resulting state.

## Validate a SKU

Check both the console record and the live site.

### Record checks

- Code matches `^[A-Z0-9][A-Z0-9-]{2,15}$` and is unique.
- Name non-empty, ≤ 140 chars, single-spaced by the app.
- Image, public, and optional affiliate URLs are `http(s)` and valid.
- Category exists and is active; image preview loads.
- Active SKU has today's WIB price filled (no "Harga hari ini belum diisi" warning).
- Price history dates are valid `YYYY-MM-DD`, never in the future, and each price is a positive integer IDR.
- If comparing against the Shopee public/affiliate link: product title/image must match, and stored app price should be ≤ the public displayed price; a lower stored price is expected from app vouchers, not a mismatch to overwrite. If stored > public, report and confirm with the user before changing anything.

### Signal rules

- Current price = latest non-empty price on or before today.
- 30-day window = last 30 WIB calendar days including today.
- Fewer than 7 price points in the window → no badge.
- `TERMURAH 30 HARI` → current equals the window minimum.
- `TUNGGU DULU` → current is above the window median.
- `HARGA WAJAR` → otherwise.

If the page shows a different price or badge, report the discrepancy before editing history.

### Live checks

First confirm console and public agree on the price. `/console/skus/<CODE>` (`Harga terakhir` / `Hari ini`) must equal the price on `/p/<CODE>`; verify with the bundled script:

```sh
python3 <skill-dir>/scripts/verify_prices.py MG-XXXXX=129900
```

Then check the rest of the live surface:

```sh
BASE=https://murahga.dimasbaguspm.dev
CODE=MG-XXXXX

curl -fsS "$BASE/api/health"; echo
curl -s -o /dev/null -w 'product: %{http_code}\n' "$BASE/p/$CODE"
curl -s -o /dev/null -w 'image: %{http_code} %{content_type}\n' "$BASE/img/$CODE"
curl -s -o /dev/null -w 'og: %{http_code} %{content_type}\n' "$BASE/og/p/$CODE.png"
curl -fsS "$BASE/sitemap.xml" | grep -q "/p/$CODE" && echo 'sitemap: present' || echo 'sitemap: absent'
curl -fsS "$BASE/p/$CODE" | grep -Eo '<title>[^<]+|TERMURAH 30 HARI|TUNGGU DULU|HARGA WAJAR|Rp[0-9.]+' | head -8
```

Expected for an active SKU:
- `/api/health`: `ok: true`, `lastError: null`, item count includes it.
- `/p/<CODE>`: 200 with the exact same formatted price shown in the console, plus expected code/category and title.
- `/img/<CODE>`: 200 `image/*` with the real product photo (not the placeholder SVG).
- `/og/p/<CODE>.png`: 200 `image/png`.
- `/sitemap.xml`: contains `/p/<CODE>`; absent when archived (archived `/p/<CODE>` must be 404).

Report failures with the exact field or URL that failed, and fix through the console. When Shopee public price and stored app price differ, report both and the gap; do not "fix" the stored app price downward/upward without user confirmation.
