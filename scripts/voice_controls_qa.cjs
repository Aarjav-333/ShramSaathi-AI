// Read-only public UI checks; no microphone or recognition accuracy claim.
const {chromium}=require(require('node:path').join(process.env.RUNTIME_NODE_MODULES,'playwright'));
const assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true});try{
 const page=await browser.newPage({viewport:{width:390,height:844}});
 await page.goto(process.env.APP_URL||'https://shramsaathi-ai.vercel.app');
 await page.getByLabel('Speech engine',{exact:true}).selectOption('local');
 const opt=page.getByRole('checkbox',{name:/Keep my next recording/});
 assert.equal(await opt.isChecked(),false);assert.equal(await page.locator('audio').count(),0);
 await opt.check();assert.equal(await opt.isChecked(),true);await opt.uncheck();
 assert.equal(await page.getByText(/Speech language:/).count(),1);
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 console.log('PASS: public mobile voice controls, explicit opt-in, language visibility, no overflow. No audio recorded.');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
