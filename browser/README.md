# whatsthediff for the browser

[Open the site](https://serband.github.io/whatsthediff/). **Run in your browser** opens the same HTML document that **Download the offline edition** saves. In the app, choose **Try example** to compare two sample workbooks or select your own files.

The app runs the published Python wheel inside Pyodide. Each comparison gets a separate worker and an in-memory filesystem. The runtime loads bundled resources from memory. The app has no upload endpoint, remote dependency fetches or analytics. Visiting the site or downloading the app contacts GitHub Pages. Use the downloaded file while disconnected if you prefer.

**Save HTML report** saves a separate report containing workbook data, including changes on hidden sheets. **Show changed cells only** excludes the unchanged cells. Use trusted, unencrypted workbooks. Browser memory and local IT policies can limit which files you can process. The app needs JavaScript, WebAssembly, workers and gzip decompression.

## Build

From this directory, use a clean Python 3.13 virtual environment and Node 24.

```sh
npm ci --ignore-scripts
python -m pip download --only-binary=:all: --no-deps --require-hashes -r requirements.txt -d wheels
python build.py
```

The three static files in `site/` are the landing page, the example screenshot and the standalone app. **Licences & sources** inside the app lists the components, upstream sources and licence texts.

## Check

Install Google Chrome for the default test. Set `BROWSER_CHANNEL=msedge` to use Microsoft Edge.

```sh
python -m pip install --no-index --find-links wheels --require-hashes -r requirements.txt
python -X utf8 -m whatsthediff ../tests/fixtures/original.xlsx ../tests/fixtures/revised.xlsx -o expected.html
node check.cjs
```

The test opens the local file offline, compares the saved report with Python, checks the workbook summary and formula edits, and exercises cancellation and invalid input. It places screenshots and reports under `test-output/`.

To test both site buttons, serve `site/` with `python -m http.server 8000 --directory site --bind 127.0.0.1`. In another terminal run `node check-site.cjs http://127.0.0.1:8000/`.

## Deployment

Manually run **Test and deploy browser edition** on main. GitHub Actions builds the static files, checks the built app offline on Windows in Edge and deploys to Pages after the test passes. Verify the public download with `node check-site.cjs https://serband.github.io/whatsthediff/`.

The browser version uses the pinned wheel in `requirements.txt`. When updating it, refresh its hash and the version shown in the app. When changing Pyodide, check its module loader, interpreter and toolchain versions, source links and notices. The PyPI release workflow runs separately.
