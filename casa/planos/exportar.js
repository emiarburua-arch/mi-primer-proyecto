// node exportar.js  -> PNG y PDF (A3) de cada plano SVG
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();
for(const n of ['planta_baja','planta_alta']){const d=path.join(__dirname,n);
const p=await b.newPage({viewport:{width:1588,height:1123},deviceScaleFactor:2});
await p.setContent('<style>@page{size:A3 landscape;margin:0}body{margin:0}svg{display:block}</style>'+fs.readFileSync(d+'.svg','utf8'));
await p.screenshot({path:d+'.png'});await p.pdf({path:d+'.pdf',width:'420mm',height:'297mm',printBackground:true,pageRanges:'1'});}
await b.close()})()
