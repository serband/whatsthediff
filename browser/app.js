let files = [null, null],
  job = null,
  reportURL = null;
function message(text, error = false) {
  $("message").textContent = text;
  $("message").classList.toggle("error", error);
}
function showFiles() {
  files.forEach((file, i) => {
    const button = $("pick" + i);
    button.querySelector(".filename").textContent = file?.name || "Choose a file or drop it here";
    button.classList.toggle("ready", !!file);
    button.title = file?.name || "";
  });
  $("go").disabled = !files.every(Boolean);
  $("swap").disabled = !files.some(Boolean);
  message("");
}
function select(i, chosen) {
  if (job || !chosen.length) return;
  if (chosen.length !== 1 || !/[.](xlsx|xlsm)$/i.test(chosen[0].name)) {
    files[i] = null;
    showFiles();
    message("Choose one .xlsx or .xlsm workbook for each version.", true);
    return;
  }
  files[i] = chosen[0];
  showFiles();
}
for (const i of [0, 1]) {
  const input = $("file" + i),
    button = $("pick" + i);
  button.onclick = () => input.click();
  input.onchange = () => {
    select(i, input.files);
    input.value = "";
  };
  button.ondragover = (e) => {
    e.preventDefault();
    button.classList.add("over");
  };
  button.ondragleave = () => button.classList.remove("over");
  button.ondrop = (e) => {
    e.preventDefault();
    button.classList.remove("over");
    select(i, e.dataTransfer.files);
  };
}
for (const event of ["dragover", "drop"]) window.addEventListener(event, (e) => e.preventDefault());
$("swap").onclick = () => {
  files.reverse();
  showFiles();
};
$("only").onchange = () => {
  $("context").textContent = $("only").checked
    ? "All changes are included. Unchanged cells are left out of the report."
    : "All changes are included, plus up to 50,000 unchanged cells, including hidden sheets.";
};
function clearFiles() {
  files = [null, null];
  $("form").reset();
  $("only").onchange();
  showFiles();
}
$("clearFiles").onclick = clearFiles;
function finish() {
  if (job) {
    job.instance.terminate();
    URL.revokeObjectURL(job.url);
    job = null;
  }
  $("demo").disabled = $("fields").disabled = false;
  $("busy").hidden = true;
}
$("cancel").onclick = () => {
  finish();
  message("Comparison cancelled.");
};
function display(data) {
  finish();
  message("");
  reportURL = URL.createObjectURL(new Blob([data.report], { type: "text/html;charset=utf-8" }));
  $("save").href = reportURL;
  $("result").textContent =
    data.count.toLocaleString() + " changed " + (data.count === 1 ? "cell" : "cells");
  $("start").hidden = true;
  $("viewer").hidden = false;
  $("report").src = reportURL;
  $("back").focus();
}
$("back").onclick = () => {
  $("report").removeAttribute("src");
  $("save").removeAttribute("href");
  URL.revokeObjectURL(reportURL);
  reportURL = null;
  $("viewer").hidden = true;
  $("start").hidden = false;
  $("go").focus();
};
async function run() {
  if (job || !files.every(Boolean)) return;
  if (!window.DecompressionStream || !window.WebAssembly || !window.Worker) {
    message(
      "This browser needs WebAssembly, workers and gzip support. Try a recent version of Chrome or Edge.",
      true,
    );
    return;
  }
  const tolerance = Number($("tol").value),
    limit = $("only").checked ? 0 : 50000;
  $("demo").disabled = $("fields").disabled = true;
  $("busy").hidden = false;
  message("Starting the offline comparison…");
  let current;
  const fail = (text) => {
    finish();
    message(text, true);
  };
  try {
    current = job = createWorker();
    current.instance.onerror = () => {
      if (job === current)
        fail(
          "The offline engine could not start. Try reopening this file in a recent version of Chrome or Edge.",
        );
    };
    current.instance.onmessage = ({ data }) => {
      if (job !== current) return;
      if (data.error) {
        const detail = data.error
          .trim()
          .split("\n")
          .pop()
          .replace(/^[\w.]+Error: /, "");
        fail(
          "Could not compare these files. Check that both are valid, unencrypted Excel workbooks. " +
            detail.slice(0, 180),
        );
      } else if (data.status) message(data.status);
      else display(data);
    };
    const inputs = await Promise.all(
      files.map(async (f) => ({ name: f.name, bytes: await f.arrayBuffer() })),
    );
    if (job === current)
      current.instance.postMessage(
        { inputs, assets, tolerance, limit },
        inputs.map((f) => f.bytes),
      );
  } catch (e) {
    if (!current || job === current)
      fail("Could not start the comparison. Check file access and browser permissions.");
  }
}
$("form").onsubmit = (e) => {
  e.preventDefault();
  run();
};
$("demo").onclick = () => {
  clearFiles();
  files = example();
  showFiles();
  run();
};
clearFiles();
$("licences").onclick = () => $("notices").showModal();
$("dismiss").onclick = () => $("notices").close();
