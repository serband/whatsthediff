"""Bundle the published Excel comparison engine and its runtime for GitHub Pages."""
from base64 import b64encode
import gzip
import hashlib
from html import escape
import json
from pathlib import Path
import shutil
from zipfile import ZipFile

source = Path(__file__).resolve().parent
runtime = source / "node_modules/pyodide"
fixtures = source.parent / "tests/fixtures"
site = source / "site"


def pack(path):
    return b64encode(gzip.compress(path.read_bytes(), compresslevel=6, mtime=0)).decode()


def read(path):
    return path.read_text(encoding="utf-8")


def build():
    if json.loads(read(runtime / "package.json"))["version"] != "314.0.8":
        raise ValueError("Check the Pyodide loader and update the source notices")
    assets = {name: pack(runtime / name) for name in (
        "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm",
        "python_stdlib.zip", "pyodide-lock.json",
    )}
    notices = [read(source / "sources.txt")]
    for path in sorted((source / "notices").glob("*.txt")):
        notices.extend([path.stem, read(path)])
    for line in read(source / "requirements.txt").splitlines():
        spec, digest = line.split(" --hash=sha256:")
        wheel, = (source / "wheels").glob(spec.replace("==", "-") + "-*.whl")
        if hashlib.sha256(wheel.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected wheel contents for {spec}")
        assets[wheel.name] = pack(wheel)
        with ZipFile(wheel) as archive:
            licences = [name for name in archive.namelist()
                        if Path(name).stem.upper() in {"LICENSE", "LICENCE"}]
            if not licences:
                raise ValueError(f"Missing licence for {spec}")
            notices.append(spec)
            notices.extend(archive.read(name).decode() for name in licences)

    demo = [b64encode((fixtures / name).read_bytes()).decode()
            for name in ("original.xlsx", "revised.xlsx")]
    page = read(source / "index.tpl")
    for marker, name in [("<!--STYLE-->", "style.tpl"), ("<!--VIEW-->", "view.tpl"),
                         ("// APP", "app.js"), ("/*WORKER*/", "worker.js")]:
        page = page.replace(marker, read(source / name))
    page = page.replace("<!--NOTICE-->", escape("\n\n".join(notices)))
    page = page.replace("/*SAMPLE*/", json.dumps(demo)).replace("/*ASSETS*/", json.dumps(assets))
    site.mkdir(exist_ok=True)
    output = site / "whatsthediff.html"
    output.write_bytes(page.encode())
    home = read(source / "home.tpl").replace("<!--SIZE-->", f"{output.stat().st_size / 1e6:.1f} MB")
    (site / "index.html").write_bytes(home.encode())
    shutil.copyfile(source.parent / "docs/comparison.png", site / "comparison.png")
    print(f"{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}")


if __name__ == "__main__":
    build()
