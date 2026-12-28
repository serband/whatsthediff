<style>
*{box-sizing:border-box}
[hidden]{display:none!important}
:root{--green:#217346;--dark:#175a34;--edge:#a9b2ac;--sub:#535c57}
body{margin:0;color:#222b26;background:white;font:16px/1.45 "Segoe UI",Calibri,Arial,sans-serif}
button,input,a{font:inherit;color:inherit}
button,a{cursor:pointer;padding:8px 21px;background:#fff;border:1px solid var(--edge);border-radius:2px;text-decoration:none}
button:hover,a:hover{border-color:var(--green);background:#edf6f0}
button:disabled{cursor:default;color:#818984;border-color:#d9dfdc;background:#f2f4f3}
:focus-visible{outline:3px solid #3480c6;outline-offset:3px}
main{display:grid;grid-template-columns:clamp(210px,22vw,312px) 1fr;min-height:100vh}
aside{display:flex;flex-direction:column;background:var(--green);color:white}
.brand{display:flex;align-items:center;gap:11px;font-size:22px;font-weight:600;letter-spacing:-.5px;margin:36px 0 52px 12%}
.brand svg{width:27px;height:27px}
.nav,aside button{display:flex;align-items:center;gap:14px;padding:12px 12%;border:0;background:none;color:white;text-align:left}
.nav{background:var(--dark);border-left:4px solid #b9e4c5;padding-left:calc(12% - 4px);font-weight:600}
aside span{font-size:23px;width:23px;line-height:1.2}
aside button:hover{background:#1b653d}
aside button:disabled{background:transparent;color:#c5d4ca}
.about{margin:auto 0 28px 12%;color:#deeee4;font-size:14px}
.work{width:min(76%,710px);margin:clamp(36px,8vh,104px) auto 32px;min-width:0}
h1{color:var(--green);font-size:clamp(30px,3.6vw,46px);font-weight:350;letter-spacing:-1.2px;line-height:1.15;margin:0}
p{color:var(--sub);margin:10px 0}
fieldset{margin:0;min-width:0;padding:0;border:none}
.pair{margin-top:34px;position:relative;display:grid;gap:23px;grid-template-columns:minmax(0,1fr)}
.field strong{font-size:15px;font-weight:600}
.file{width:100%;padding:13px 15px;display:flex;align-items:center;gap:13px;margin-top:6px;color:var(--sub);text-align:left;background:#f9fbfa}
.file svg{width:32px;height:32px;flex:none;color:var(--green)}
.file.ready{background:white;color:#202823}
.file:is(:hover,.over){background:#e9f6ed;border-color:var(--green)}
.filename{white-space:nowrap;text-overflow:ellipsis;overflow:hidden}
.browse{margin-left:auto;font-weight:600;color:var(--green);font-size:14px;padding:4px 0 4px 16px;border-left:1px solid #d0d9d3}
#swap{position:absolute;top:calc(50% - 6px);right:0;font-size:19px;width:36px;height:34px;line-height:1;padding:0;color:var(--green)}
#swap:disabled{color:#8c978e}
h2{font-size:19px;font-weight:500;color:var(--green);border-bottom:1px solid #dae1dd;margin:28px 0 16px;padding-bottom:6px}
.settings,.check,.actions,.busy,.bar,footer{display:flex;align-items:center;gap:12px}
.settings{font-size:15px;flex-wrap:wrap}
#tol{width:99px;padding:6px 8px;border:1px solid var(--edge);border-radius:2px}
.check{gap:7px;margin-left:15px;cursor:pointer}
input[type=checkbox]{margin:0;width:17px;height:17px;accent-color:var(--green)}
.small,footer{font-size:14px;color:var(--sub)}
.actions{margin-top:28px}
.primary:not(:disabled),.bar a{background:var(--green);border-color:var(--green);color:white;font-weight:600}
.primary:hover:not(:disabled),.bar a:hover{background:var(--dark)}
.busy{margin-top:16px}
progress{accent-color:var(--green)}
#message{color:var(--green);font-size:15px}
#message.error{color:#a42a17}
footer{border-top:1px solid #dae1dd;margin-top:34px;padding-top:15px;gap:7px}
footer svg{color:var(--green);width:18px;height:18px;flex:none}
#viewer{display:flex;flex-direction:column;height:100vh;height:100dvh}
.bar{padding:5px 10px;justify-content:space-between;font-size:14px;background:#f4f6f5}
.bar a,.bar button{padding:5px 12px}
iframe{display:block;border:none;flex:1;min-height:0;width:100%}
@media(max-width:830px){
main{display:block}aside{flex-direction:row;align-items:center;justify-content:space-between}
.brand{margin:14px 16px;font-size:19px}.nav,.about{display:none}aside button{padding:12px 16px;font-size:15px;gap:4px}
.work{width:90%;margin:28px auto}.check{margin-left:0}.pair{margin-top:24px}
}
@media(max-width:555px){
#result{display:none}.settings{font-size:14px}.check{width:100%}
.file{font-size:14px;gap:7px;padding:10px 8px}.file svg{width:24px}.browse{font-size:13px;padding-left:6px}
h1{font-size:29px}.small,footer{font-size:13px}.brand{gap:6px;margin:12px;font-size:18px}.brand svg{width:23px}
aside button{padding:12px 8px}footer{margin:22px 0}
}

#licences{font-size:13px;padding:6px 0;text-decoration:underline}
dialog{width:min(720px,90vw);padding:0;border:1px solid var(--edge);color:inherit}
dialog::backdrop{background:#13261e80}
dialog div{display:flex;align-items:center;justify-content:space-between;padding:10px 16px;background:#edf6f0}
dialog pre{margin:0;max-height:62vh;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;overflow:auto;font-size:13px}
@media(max-width:830px){.about{display:block;position:absolute;bottom:0;margin:0 5%;font-size:0}.about br,.about small{display:none}main{position:relative;padding-bottom:32px}#licences{color:var(--green);padding:6px}}
</style>
