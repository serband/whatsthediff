<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; worker-src blob:; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; style-src 'unsafe-inline'; frame-src blob:; img-src data:; base-uri 'none'; form-action 'none'; connect-src 'none'">
<link rel="icon" href="data:,">
<title>whatsthediff · Compare workbooks</title>
<!--STYLE-->
</head>
<body>
<!--VIEW-->
<script type="text/plain" id="worker">/*WORKER*/</script>
<script>
const assets=/*ASSETS*/, sample=/*SAMPLE*/;
const $=id=>document.getElementById(id);
const createWorker=()=>{
  const url=URL.createObjectURL(new Blob([$('worker').textContent],{type:'text/javascript'}));
  try {return {instance:new Worker(url),url}}
  catch(err){URL.revokeObjectURL(url);throw err}
};
function example(){return sample.map((data,i)=>new File([Uint8Array.from(atob(data),s=>s.charCodeAt(0))],i?'revised.xlsx':'original.xlsx'))}
// APP
</script>
</body>
</html>
