// Run against a local HTTP server or the public GitHub Pages URL.
const { chromium } = require("playwright");
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const address = process.argv[2];
(async () => {
  const b = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || "chrome" });
  try {
    const ctx = await b.newContext({ viewport: { width: 1320, height: 800 } });
    const p = await ctx.newPage();
    const out = path.join(__dirname, "test-output");
    fs.mkdirSync(out, { recursive: true });
    const errors = [],
      requests = [];
    p.on("pageerror", (err) => errors.push(err.message));
    const response = await p.goto(address);
    assert(response.ok());
    assert(await p.locator("figure img").evaluate((el) => el.naturalWidth === 1260));
    await p.screenshot({ path: path.join(out, "home.png"), fullPage: true });
    await p.setViewportSize({ width: 390, height: 844 });
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= 390));
    await p.screenshot({ path: path.join(out, "phone.png"), fullPage: true });
    const dl = p.waitForEvent("download");
    await p.click("a[download]");
    const file = await dl;
    assert.equal(file.suggestedFilename(), "whatsthediff.html");
    const target = path.join(out, "downloaded.html");
    await file.saveAs(target);
    await p.setViewportSize({ width: 1280, height: 820 });
    await p.getByRole("link", { name: "Run in your browser" }).click();
    await p.waitForURL(new URL("whatsthediff.html", address).href);
    await p.locator("#demo").waitFor();
    ctx.on("request", (r) => {
      if (/^https?:/.test(r.url())) requests.push(r.url());
    });
    for (const offline of [false, true]) {
      if (offline) {
        await ctx.setOffline(true);
        await p.goto(pathToFileURL(target).href);
      }
      await p.click("#demo");
      const frame = p.frameLocator("#report");
      await frame.locator("#summaryTab").click();
      assert.deepEqual(await frame.locator("#sumRows tr.sum td").allTextContents(), [
        "Workbook total",
        "",
        "9",
        "4",
        "3",
        "16",
        "1",
      ]);
      console.log(offline ? "Offline download" : "Hosted app", "verified all 16 changes");
    }
    assert.deepEqual(requests, []);
    assert.deepEqual(errors, []);
  } finally {
    await b.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
