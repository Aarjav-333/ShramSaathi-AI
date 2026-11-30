const fs=require('node:fs');const path=require('node:path');const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.RUNTIME_NODE_MODULES?path.join(process.env.RUNTIME_NODE_MODULES,'playwright'):'playwright');
(async()=>{
 const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true});const page=await browser.newPage({viewport:{width:1360,height:800}});
 await page.goto(pathToFileURL(path.resolve('submission/ShramSaathi_AI_Pitch_Deck.html')).href);await page.emulateMedia({media:'print'});await page.evaluate(()=>document.fonts.ready);
 const count=await page.locator('.slide').count();if(count!==10)throw new Error('Expected 10 slides');
 const overflow=await page.locator('.text').evaluateAll(nodes=>nodes.filter(n=>n.scrollHeight>n.clientHeight+3||n.scrollWidth>n.clientWidth+3).map(n=>n.textContent));
 if(overflow.length)throw new Error('Overflow: '+JSON.stringify(overflow));
 for(let i=0;i<count;i++)await page.locator('.slide').nth(i).screenshot({path:`tmp/pitch/html-slide-${String(i+1).padStart(2,'0')}.png`});
 await page.pdf({path:'submission/ShramSaathi_AI_Pitch_Deck.pdf',printBackground:true,preferCSSPageSize:true});
 await browser.close();console.log('Pitch HTML printed: 10 slides, no text overflow, selectable text PDF created.');
})().catch(e=>{console.error(e);process.exit(1);});
