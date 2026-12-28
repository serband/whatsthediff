<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Compare two Excel workbooks side by side. Find changed values, edited formulas and different saved results. Runs locally in your browser, even offline.">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%23217346' d='M0 0h24v24H0z'/%3E%3Cpath stroke='white' fill='none' d='M3 4h18v16H3zm0 5h18M3 14h18M9 9v11m6-11v11'/%3E%3C/svg%3E">
<title>whatsthediff · Compare Excel workbooks</title>
<style>
*{box-sizing:border-box}
body{--green:#217346;--dark:#133e2b;--rule:#cbd7cf;margin:0;min-height:100vh;display:flex;flex-direction:column;color:#202923;background:white;font:16px/1.52 "Segoe UI",Arial,sans-serif}
header{background:var(--green);color:white}
header div,main,footer{width:min(91%,1390px);margin:auto}
header div,nav,.logo,.action,.note,footer{display:flex;align-items:center}
header div,footer{justify-content:space-between}
header div{height:62px}
.logo{font-size:22px;letter-spacing:-.75px;font-weight:650;gap:10px}
nav{gap:28px;font-size:14px}
a{color:inherit;text-underline-offset:4px}
nav a,.action{text-decoration:none}
nav a:hover{text-decoration:underline}
main{display:grid;grid-template-columns:34% minmax(0,1fr);align-items:center;gap:5%;padding:58px 0}
h1{font-size:clamp(42px,4.4vw,70px);color:var(--dark);font-weight:600;letter-spacing:-.052em;line-height:1.06;margin:0}
h1 span{display:block;color:var(--green)}
.intro{font-size:clamp(17px,1.4vw,21px);line-height:1.5;color:#424f49;margin:20px 0 30px}
.action{background:var(--green);color:white;border:1px solid var(--green);padding:13px 17px;gap:12px;font-size:16px;font-weight:600;border-radius:3px;margin:10px 0;max-width:350px}
.action:hover{background:#185a36}
.action svg,.note svg{width:21px;height:21px;flex:none;stroke:currentColor;fill:none;stroke-width:1.8}
.download{color:var(--green);background:white}
.download:hover{background:#eff7f2}
.download small{margin-left:auto;white-space:nowrap;font-size:12px;font-weight:400}
.note{margin:22px 0 0;align-items:flex-start;gap:9px;color:#425448;font-size:14px;max-width:345px}
.note svg{color:var(--green);width:18px}
figure{margin:0;min-width:0}
figure a{display:block;box-shadow:0 9px 25px #153a231a;outline:1px solid #a8b9ae;cursor:zoom-in}
a:focus-visible{outline:3px solid #4287d6;outline-offset:4px}
img{display:block;width:100%;height:auto}
figcaption{margin-top:18px;line-height:1.5;font-size:15px;color:#45544c}
code{font:14px Consolas,monospace;color:#19261f}
mark{padding:3px 5px;background:#ffcfb9;color:#74300e;font-weight:600}
footer{margin:0 auto;padding:18px 0 24px;border-top:1px solid var(--rule);color:#53635a;font-size:14px;gap:10px;flex-wrap:wrap}
footer a{color:var(--green)}
@media(max-width:1050px){main{grid-template-columns:36% minmax(0,1fr);gap:4%}.action{font-size:15px;gap:8px;padding:12px 10px}.intro{margin:16px 0 22px}}
@media(max-width:880px){main{display:block;max-width:690px;padding:36px 0}h1 span{display:inline}.action{max-width:none;padding:13px 17px}.intro{max-width:590px}.note{max-width:none;margin-top:14px}figure{margin-top:34px}nav{gap:16px}}
@media(max-width:580px){.logo{font-size:19px;gap:6px}nav{font-size:13px}nav a:nth-child(2){display:none}h1{font-size:clamp(35px,8vw,42px)}header div{height:53px}footer{font-size:13px;padding:12px 0;gap:4px}main{padding:24px 0}figure{margin-top:24px}.intro{font-size:16px}.action{padding:12px}figcaption{font-size:14px}}
</style>
</head>
<body>
<header><div>
<span class="logo"><svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true"><path d="M2 3h24v22H2zm0 6h24M2 17h24M10 9v16M18 9v16" fill="none" stroke="white" stroke-width="2"/><path d="M2 3h24v6H2z" fill="white"/></svg>whatsthediff</span>
<nav><a href="https://github.com/serband/whatsthediff/blob/main/GUIDE.md">Guide</a><a href="https://pypi.org/project/whatsthediff/">Python package</a><a href="https://github.com/serband/whatsthediff">GitHub ↗</a></nav>
</div></header>
<main>
<section>
<h1>Which cells <span>changed?</span></h1>
<p class="intro">Compare two Excel workbooks side by side. See changed values, edited formulas and differences in saved results, with totals for every sheet.</p>
<a class="action" href="whatsthediff.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 4h20v16H2zM2 9h20M5 6.5h2m2 0h2"/></svg>Run in your browser</a>
<a class="action download" href="whatsthediff.html" download="whatsthediff.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v13m-5-5 5 5 5-5M3 15v6h18v-6"/></svg>Download the offline edition <small><!--SIZE--></small></a>
<p class="note"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7a5 5 0 0110 0v3M5 10h14v11H5zM12 14v3"/></svg><span>Your workbooks stay on this device. Open the downloaded HTML file to compare offline.</span></p>
</section>
<figure>
<a href="comparison.png" aria-label="Enlarge the example comparison"><img width="1260" height="800" src="comparison.png" alt="Original and revised Orders sheets with the edited cells highlighted and cell E7 selected."></a>
<figcaption><mark>Orders!E7</mark> still shows 18,000. Someone replaced <code>=B7*C7</code> with a fixed value.</figcaption>
</figure>
</main>
<footer><span>For when <code>final.xlsx</code> and <code>final_FINAL.xlsx</code> disagree.</span><a href="https://github.com/serband/whatsthediff/issues">Report an issue</a></footer>
</body>
</html>
