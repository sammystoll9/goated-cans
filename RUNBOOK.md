# Runbook: find new flavors and add their cans

This is what a scheduled run does for the GOATED Energy phone widget. The widget reads `flavors.json` and loads `cans/<name>.png` from this repo, so adding a flavor here is all it takes for it to show up.

## Goal
Find energy drink flavors launched by these 11 brands that are not in `flavors.json` yet, and add each one with a fully isolated, transparent-background PNG of a single can.

Brands and PNG name prefixes: Ghost `ghost`, Batch 27 `batch27`, Bum `bum`, Alani Nu `alani`, Gorilla Mind `gorilla`, Monster `monster`, Ryse `ryse`, ABE `abe`, Phorm `phorm`, Grizzly `grizzly`, C4 `c4`. Do not add new brands. Do not remove or rename existing flavors.

## What counts as a new flavor
- A ready-to-drink canned energy drink flavor sold by one of the 11 brands. Not powders, pre-workout, sticks, hydration, protein, variety packs or merch.
- Not already listed for that brand in `flavors.json` (compare names ignoring case and punctuation; "Hawaiian Shaved Ice" and "hawaiian-shaved-ice" are the same).
- Actually launched or listed for sale (on the brand's own store or site, or confirmed by a retailer or trade news). Announcements with no product page and no can photo are skipped and logged.

## Where to look, in this order
1. The brand's own store. Shopify stores list everything as JSON at `https://<host>/products.json?limit=250&page=N`: `www.alaninu.com` (type "Drinks", handles `energy-drink-<flavor>`), `drinkgrizzly.com`, `gorillamind.com` (the energy drink product has one variant per flavor), `1stphorm.com` (Phorm Energy), `www.ghostlifestyle.com`. `tools/store_dump.py` downloads these. Monster's site is `www.monsterenergy.com` (not Shopify).
2. Web search for "<brand> new energy drink flavor" for each of the 11 brands, looking at the last 60 days of results. Prefer the brand's own site, then BevNET, Stack3d, and retailers such as HEB, Vitamin Shoppe and Bulldog Nutrition.
3. Only hosts this session's network settings allow can be downloaded. If a host is blocked, log it and skip, do not work around it.

## For each new flavor
1. Find a single-can photo, brand site first. A photo of a case or tray is only usable for Batch 27 and ABE, where `tools/extract_front.py` pulls out the front can. Never fake a can.
2. Download it into a new empty working folder (not into the repo). Name the file `<prefix>-<flavor-slug>.img`.
3. Cut it out: `python3 -I tools/cutout.py <src folder> <out folder>`. It handles white-background photos, transparent PNGs with drop shadows, and keeps a clean 480 px tall PNG. For case photos use `tools/extract_front.py` (see its header for the side and THR/BOT settings).
4. Look at the result on a coloured and a dark background (`tools/zoom.py <folder> out.png blue|dark <names...>`). Accept only if: the can is whole, the edges are clean (no white fringe, no chewed edges, no shadow), nothing from the background or neighbouring cans is left. Otherwise skip it and log why.
5. Copy the PNG to `cans/<prefix>-<flavor-slug>.png` (lowercase letters, digits, dashes).
6. Add the flavor to that brand's `drinks` list in `flavors.json`: `{"f": "Flavor Name", "i": "<prefix>-<flavor-slug>", "u": "<https product page>"}`. Add `"mg"` only if the caffeine differs from the brand's. Keep the JSON valid. Set `"updated"` to today's date.

## Finish
- Append a dated line per decision to `NEW_FLAVORS.md`: added (with source link), or skipped (with the reason: no clean single-can photo, blocked host, not launched yet).
- Commit with a message that lists the added flavors and push to `main`. If nothing was added, log that and push only the log.
- Report in the final message: flavors added, flavors skipped and why. Never claim a flavor was added unless its PNG and JSON entry were pushed and the raw URL returned 200.

## Status badges (small widget)
Each drink in `flavors.json` can carry facts, and the widget works out the badge from today's date, so badges switch on and off by themselves:
- `"l"`: launch date, `YYYY-MM-DD` (the real one, or the expected one for a drink that is not out yet).
- `"r"`: most recent restock date.
- `"a"`: the date the drink was added (today's date when you add it). The widget makes it the drink of the day the very next day. Several added the same day go out one a day (launched first, then confirmed upcoming, then the rest). A drink added later jumps ahead of the queue. Always set `"a"` on every new drink, with the real date you add it.
- `"st"`: only for a drink that is NOT out yet. `"soon"` = confirmed by the company (press release, its own site or store, official can art). `"rumor"` = not confirmed by the company. Remove `"st"` once it launches (or leave it: it stops counting when `l` has passed).
Badge rules: NEW = launched in the last 60 days. IT'S BACK! = restocked in the last 30 days (`r`). COMING SOON = `st` is `soon`. RUMORED = `st` is `rumor`. NEW beats IT'S BACK!. A drink with no `l`, `r` or `st` gets no badge. Only add a date that a source backs up; if there is no source, leave it out.
When a photo is sent by the owner: cut it out as above, add the drink, set `l` / `st` from what the sources say, and log it in `NEW_FLAVORS.md`.
