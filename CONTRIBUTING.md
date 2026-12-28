# Contributing / 參與開發

Open an issue describing the device, browser, steps, expected result and observed result. Remove private entries, photos and credentials. 請提供重現步驟及瀏覽器版本，並移除個人資料。

Start a branch from main. Keep changes focused and preserve Traditional Chinese labels, keyboard navigation and touch controls. Credit new assets and check redistribution rights. Do not commit secrets, tracking code or real user data.

Run from the repository root with Python 3, Node.js and Playwright in a virtual environment.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
for f in *.js lib/*.js; do node --check "$f" || exit 1; done
python3 tests/smoke.py
```

The browser test serves a subdirectory, blocks external requests and checks desktop and mobile clocks, QR rendering, address redaction and offline reload. Set CAPTURE=1 to refresh screenshots. For live cards, separately verify success and failure states against permitted endpoints. Update sw.js cache version and asset URLs in both index.html and sw.js when changing cached files.

After editing `sw.js`, set `data-sw-version` on the controls script in `index.html` to the first ten hexadecimal characters of the worker's SHA-256. This makes the new worker available even while the CDN caches the previous version.

Submit a pull request describing the user benefit, trade-offs and checks performed. Include screenshots for visual changes. Contributions must be yours to share under the project licence. Report security issues privately to the maintainer before publishing details.
