// node cover.js templates/v-x.html out.jpg <t>  -> screenshot of frame t (1080x1920) for reel cover
const {chromium}=require('playwright');const path=require('path');const [,,html,out,t]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.resolve(html));await p.evaluate(()=>document.fonts.ready);
await p.evaluate(t=>render(t),parseFloat(t));await p.screenshot({path:out,type:'jpeg',quality:92});await b.close()})();
