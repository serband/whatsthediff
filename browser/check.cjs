const path = require("node:path"),
  { pathToFileURL } = require("node:url");
const { chromium } = require("playwright"),
  assert = require("node:assert/strict"),
  fs = require("node:fs");
(async () => {
  const channel = process.env.BROWSER_CHANNEL || "chrome";
  const b = await chromium.launch({ channel });
  fs.mkdirSync(path.join(__dirname, "test-output"), { recursive: true });
  process.chdir(path.join(__dirname, "test-output"));
  try {
    const ctx = await b.newContext({ offline: true, viewport: { width: 1260, height: 820 } });
    const p = await ctx.newPage();
    p.setDefaultTimeout(30000);
    const agent = await p.evaluate(() => navigator.userAgent);
    console.log(agent);
    if (channel === "msedge") assert.match(agent, /Edg\//);
    const requests = [],
      errors = [];
    ctx.on("request", (r) => {
      if (/^https?:/.test(r.url())) requests.push(r.url());
    });
    p.on("console", (m) => {
      if (m.type() === "error") console.log(m.text().slice(0, 300));
    });
    p.on("pageerror", (e) => {
      errors.push(e.message);
      console.log("pageerror", e.message, e.stack?.slice(-350));
    });
    await p.goto(pathToFileURL(path.join(__dirname, "site/whatsthediff.html")).href);
    await p.screenshot({ path: "start.png" });
    await p.click("#licences");
    const notices = await p.locator("#notices").innerText();
    for (const name of [
      "Mozilla Public License",
      "et_xmlfile==",
      "openpyxl==",
      "whatsthediff==",
      "Emscripten",
      "CPython",
    ])
      assert(notices.includes(name));
    await p.click("#dismiss");
    const view = p.frameLocator("#report");
    const wait = async () => {
      await p.locator("#viewer:visible,#message.error").first().waitFor();
      if (await p.locator("#message.error").count())
        throw Error(await p.locator("#message").textContent());
      await view.locator("#total").waitFor();
    };
    const save = async (name) => {
      const dl = p.waitForEvent("download");
      await p.click("#save");
      await (await dl).saveAs(name);
      const data = fs.readFileSync(name, "utf8");
      return JSON.parse(data.split('id="payload">')[1].split("</script>")[0]);
    };
    await p.click("#demo");
    console.log(await p.locator("#message").textContent());
    await wait();
    console.log("demo", await view.locator("#total").innerText());
    assert.equal(await view.locator("#body tr").count(), 16);
    await view.locator('tr:has-text("Formula to value")').click();
    assert.match(await view.locator("#status").textContent(), /Orders!E7.*same saved value/);
    assert.deepEqual(await view.locator(".fx code").allTextContents(), ["=B7*C7", "18000"]);
    await view.locator("#status").filter({ hasText: "E7" }).waitFor();
    await p.screenshot({ path: "comparison.png" });
    await view.locator("#summaryTab").click();
    const totals = await view.locator("#sumRows tr.sum td").allTextContents();
    console.log("totals", totals);
    assert.deepEqual(totals, ["Workbook total", "", "9", "4", "3", "16", "1"]);
    await view.locator("#sumRows tr.sum td:nth-child(4) button").click();
    assert.equal(await view.locator("#body tr").count(), 4);
    const data = await save("saved.html");
    const expected = fs.readFileSync(path.join(__dirname, "expected.html"), "utf8");
    assert.equal(fs.readFileSync("saved.html", "utf8"), expected.replaceAll("\r\n", "\n"));
    assert.deepEqual(data, JSON.parse(expected.split('id="payload">')[1].split("</script>")[0]));
    const reopen = await ctx.newPage();
    await reopen.goto(pathToFileURL(path.resolve("saved.html")).href);
    assert.equal(await reopen.locator("#body tr").count(), 16);
    await reopen.close();
    await p.click("#back");
    await p.click("#clearFiles");
    assert(await p.isDisabled("#go"));
    const input = (name) => ({
      name: "My budget.xlsx",
      mimeType: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      buffer: fs.readFileSync(path.join(__dirname, "../tests/fixtures", name + ".xlsx")),
    });
    await p.setInputFiles("#file0", input("revised"));
    await p.setInputFiles("#file1", input("original"));
    await p.click("#swap");
    await p.check("#only");
    await p.fill("#tol", "20");
    await p.click("#go");
    await wait();
    const second = await save("second.html");
    console.log("same names", second.before, second.after, second.context.length, second.summary);
    assert.equal(second.context.length, 0);
    assert.equal(second.tolerance, 20);
    assert.equal(second.summary.hardcoded, 1);
    assert.equal(second.before, second.after);
    assert.equal(second.summary.cells, 12);
    await p.click("#back");
    await p.setInputFiles("#file1", { ...input("original"), buffer: Buffer.from("invalid") });
    await p.click("#go");
    await p.locator("#message.error").waitFor();
    console.log("invalid", await p.locator("#message").innerText());
    await p.click("#demo");
    await p.click("#cancel");
    assert(await p.isEnabled("#go"));
    await p.click("#clearFiles");
    await p.setViewportSize({ width: 390, height: 844 });
    await p.screenshot({ path: "mobile.png", fullPage: true });
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= 390));
    assert.deepEqual(requests, []);
    assert.deepEqual(errors, []);
    console.log("OK. No external network requests or browser errors.");
  } finally {
    await b.close();
  }
})().catch((error) => {
  console.error(error.message.slice(0, 600), error.stack.split("\n").slice(-4));
  process.exitCode = 1;
});
