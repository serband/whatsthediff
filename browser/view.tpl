<svg width="0" height="0" style="position:absolute" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
<symbol id="sheet" viewBox="0 0 32 32">
<path d="M4 2h16l7 7v21H4Z" fill="white" stroke="currentColor" stroke-width="1.6"/>
<path d="M20 2v8h7M8 14h15v11H8zM8 19h15M15 14v11" stroke="currentColor" fill="none" stroke-width="1.6"/>
</symbol>
<symbol id="grid" viewBox="0 0 28 28">
<path d="M2 3h24v22H2zm0 6h24M2 17h24M10 9v16M18 9v16" fill="none" stroke="currentColor" stroke-width="2"/>
<path d="M2 3h24v6H2z" fill="currentColor"/>
</symbol>
</svg>
<main id="start">
<aside>
<div class="brand"><svg aria-hidden="true"><use href="#grid"/></svg>whatsthediff</div>
<div class="nav"><span aria-hidden="true">⇄</span> Compare files</div>
<button type="button" id="demo"><span aria-hidden="true">▷</span> Try example</button>
<div class="about">Offline edition<br><small>whatsthediff 0.1.0</small><br><button type="button" id="licences">Licences &amp; sources</button></div>
</aside>
<section class="work">
<h1>Compare workbooks</h1>
<p>See changes to values, formulas and saved results side by side.</p>
<noscript>Enable JavaScript in your browser to compare files.</noscript>
<form id="form">
<fieldset id="fields">
<div class="pair">
<div class="field"><strong>Original workbook</strong>
<button type="button" class="file" id="pick0" aria-label="Choose original workbook"><svg aria-hidden="true"><use href="#sheet"/></svg><span class="filename">Choose a file or drop it here</span><span class="browse">Browse…</span></button>
<input hidden type="file" id="file0" accept=".xlsx,.xlsm"></div>
<button type="button" id="swap" title="Swap workbooks" aria-label="Swap workbooks" disabled>⇅</button>
<div class="field"><strong>Revised workbook</strong>
<button type="button" class="file" id="pick1" aria-label="Choose revised workbook"><svg aria-hidden="true"><use href="#sheet"/></svg><span class="filename">Choose a file or drop it here</span><span class="browse">Browse…</span></button>
<input hidden type="file" id="file1" accept=".xlsx,.xlsm"></div>
</div>
<p class="small">Use trusted, unencrypted .xlsx or .xlsm files. Macros are never run.</p>
<h2>Comparison options</h2>
<div class="settings">
<label for="tol">Numeric tolerance</label>
<input id="tol" type="number" min="0" step="any" value="0" required>
<label class="check"><input type="checkbox" id="only"> Show changed cells only</label>
</div>
<p class="small" id="context">All changes are included, plus up to 50,000 unchanged cells, including hidden sheets.</p>
<div class="actions"><button class="primary" id="go" type="submit" disabled>Compare files</button><button type="button" id="clearFiles">Clear</button></div>
</fieldset>
<div class="busy" id="busy" hidden><progress aria-label="Comparing files"></progress><button type="button" id="cancel">Cancel</button></div>
<p id="message" role="status" aria-live="polite"></p>
</form>
<footer><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M7 10V7a5 5 0 0110 0v3M5 10h14v11H5zM12 14v3" stroke="currentColor" stroke-width="2" fill="none"/></svg>Runs on this device. No uploads or internet connection required.</footer>
</section>
</main>
<section id="viewer" hidden>
<div class="bar"><button type="button" id="back">← Back to files</button><span id="result"></span><a id="save" download="comparison.html">Save HTML report</a></div>
<iframe title="Workbook comparison" id="report" sandbox="allow-scripts"></iframe>
</section>
<dialog id="notices" aria-label="Licences and source code"><div><strong>Licences and source code</strong><button type="button" id="dismiss">Close</button></div><pre><!--NOTICE--></pre></dialog>
