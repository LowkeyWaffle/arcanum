# Contributing to Arcanum

Open index.html in a WebGL-capable browser. The game is a single file. Keep the bundled three.js license intact and avoid reformatting the minified library. Changes to storage should preserve the v1 format and handle unavailable browser storage.

## Run the regression checks

Use Python 3.10 or newer in an isolated environment. The test uses system Chromium when available, or Playwright's Chromium otherwise.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright==1.62.0
python -m playwright install chromium
python tests/browser.py
```

The test serves the local file from memory, blocks other requests and uses temporary desktop and touch browser contexts. It checks the warning, save slots, settings labels, comfort preset, write failures and in-run reload guard. It does not exercise a complete tournament. Never test with your only copy of a real save.

For gameplay changes, include the mode, round, device, browser and a short reproduction. For a save bug, share only a synthetic example. For visual changes, note whether the comfort preset was enabled. Do not include account details or private browser data. Report sensitive issues privately through GitHub private vulnerability reporting if enabled.

Before opening a pull request, include the exact checks run, any untested browsers and the expected effect on existing saves. Keep unrelated changes separate.
