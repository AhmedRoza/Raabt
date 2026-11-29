# Tests

Browser tests for the UI (`shell/ui.html`) using Python, Playwright and Chrome. They do not run the Windows exe. Nothing here has been run on real Windows.

Run everything from the repository root:

    python3 tests/mk.py        # builds /tmp/test.html from shell/ui.html, the wasm and the logo
    python3 tests/smoke.py     # any other file in tests/

Each script prints PASS/FAIL lines or a final count. `ng.py` and `subj.py` take up to a minute. `about.py` checks that the version in Cargo.toml, winres.json and the About dialog match.

Fonts: the tests only use the open-licensed fonts in `shell/fonts`.
