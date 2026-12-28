// All dependencies are embedded. Never fall back to fetching remote resources.
async function compare({ assets, inputs, tolerance, limit }) {
  const resources = new Map();
  for (const [key, data] of Object.entries(assets)) {
    const bytes = Uint8Array.from(atob(data), (c) => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    resources.set(key, new Uint8Array(await new Response(stream).arrayBuffer()));
  }
  const base = "https://offline.invalid/";
  self.fetch = async (url) => {
    const key = String(url).slice(base.length);
    if (!String(url).startsWith(base) || !resources.has(key)) throw Error("Unknown resource");
    return new Response(resources.get(key), {
      headers: {
        "Content-Type": key.endsWith(".wasm") ? "application/wasm" : "application/octet-stream",
      },
    });
  };
  async function moduleFor(key) {
    const url = URL.createObjectURL(new Blob([resources.get(key)], { type: "text/javascript" }));
    try {
      return await import(url);
    } finally {
      URL.revokeObjectURL(url);
    }
  }
  const { loadPyodide } = await moduleFor("pyodide.mjs");
  const py = await loadPyodide({
    indexURL: base,
    packageBaseUrl: base,
    lockFileContents: JSON.parse(new TextDecoder().decode(resources.get("pyodide-lock.json"))),
    createPyodideModule: (await moduleFor("pyodide.asm.mjs")).default,
  });
  for (const [name, data] of resources)
    if (name.endsWith(".whl")) py.unpackArchive(data, "zip", { extractDir: "/app" });
  resources.clear();
  py.runPython("import sys; sys.path.insert(0, '/app'); from whatsthediff import compare");
  self.postMessage({ status: "Comparing worksheets…" });
  const paths = inputs.map(({ name, bytes }, i) => {
    const dir = "/book" + i;
    py.FS.mkdir(dir);
    const path = dir + "/" + name.replace(/[\\/\0]/g, "_");
    py.FS.writeFile(path, new Uint8Array(bytes));
    return path;
  });
  py.globals.set("before_path", paths[0]);
  py.globals.set("after_path", paths[1]);
  py.globals.set("tolerance", tolerance);
  py.globals.set("limit", limit);
  const count = py.runPython(
    "diff=compare(before_path, after_path, tolerance=tolerance, context_limit=limit)\nlen(diff.changes)",
  );
  self.postMessage({ status: "Preparing the report…" });
  py.runPython("diff.to_html('/comparison.html')");
  const report = py.FS.readFile("/comparison.html").buffer;
  self.postMessage({ report, count }, [report]);
}
self.onmessage = (e) =>
  compare(e.data).catch((error) => self.postMessage({ error: String(error) }));
