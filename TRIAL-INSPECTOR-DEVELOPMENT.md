# Offline archive inspector (development)

A standalone HTML inventory interface generated from the same 43 pinned
archive hashes used by the Python trial verifier. Save the generated HTML
and open it in a current browser. The file chooser explicitly selects local
ZIP files; SHA-256 runs locally through Web Crypto. The interface never
unpacks or executes an archive, and the content security policy forbids
network requests. The explicit download links can navigate if clicked.
An exact pin only establishes byte identity, not trial success or general
software safety. The separate Python verifier remains the execution entry point.

The development checks are:

```sh
python -S -B build_trial_inspector.py --check
node test_trial_inspector.mjs /path/to/verified-source-zips
python -m pip install playwright==1.62.0
python -m playwright install chromium --only-shell
python -B test_trial_inspector_browser.py . /path/to/verified-source-zips
```

Observed locally: all 43 independently downloaded known archives
(25,494,639 bytes) matched using actual Node Web Crypto and synthetic DOM
controls. Renamed duplicates, changed bytes, oversized files and an excessive
selection were differentiated. The initial local test was not a real browser test. A separate [hosted Chrome replay](https://github.com/aevumworks/aevumworks/actions/runs/53090320874) passed in Chrome Headless Shell 151.0.7922.34 at a 360px viewport: 3 actual pinned archives (1,728,226 bytes), three exact matches, duplicate/changed/empty controls, no JavaScript errors and zero external page requests. The first CI attempt failed because the test used a JavaScript string wait rejected by the page CSP; the fixed test used locator assertions without changing the CSP. This was not a test on a physical phone. No account, API or model calls are needed.
