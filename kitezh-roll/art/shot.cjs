const {chromium}=require(process.env.PW);const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:j.s||1});
await p.route(/twitch\.tv/,r=>r.abort());
await p.goto(j.url);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
if(j.js)await p.evaluate(j.js);await p.waitForTimeout(150);
await p.screenshot({path:j.out,omitBackground:!!j.t});await p.close();}
await b.close();})().catch(e=>{console.error(e);process.exit(1)});
