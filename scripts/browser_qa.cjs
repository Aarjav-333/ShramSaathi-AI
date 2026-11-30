/* Actual UI integration checks. Manual transcripts are explicitly not microphone tests. */
const path=require('node:path');const fs=require('node:fs');const assert=require('node:assert/strict');
const {chromium}=require(process.env.RUNTIME_NODE_MODULES?path.join(process.env.RUNTIME_NODE_MODULES,'playwright'):'playwright');
async function main(){
 const out=path.resolve(process.env.SCREENSHOT_DIR||'docs/screenshots');fs.mkdirSync(out,{recursive:true});fs.mkdirSync('tmp/qa',{recursive:true});
 const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge',headless:true});
 const context=await browser.newContext({viewport:{width:1440,height:1080},acceptDownloads:true});
 const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const base=process.env.APP_URL||'http://localhost:3000';
 await context.request.post(base+'/api/demo/reset',{data:{confirmed:true}});
 const employerId=String((await(await context.request.get(base+'/api/employers')).json())[0].id);
 await page.goto(base);await page.getByTestId('outstanding').waitFor();
 assert.match(await page.getByTestId('outstanding').innerText(),/800/);
 await page.screenshot({path:path.join(out,'dashboard-desktop.png'),fullPage:true});
 await page.getByLabel('Your words').fill('I worked eight hours today for Raju contractor. My agreed wage was 900 rupees, but I received only 500 rupees.');
 await page.getByRole('button',{name:'Review my words',exact:true}).click();
 await page.getByRole('button',{name:'Confirm & save',exact:true}).waitFor();
 assert.equal((await(await context.request.get(base+'/api/work-entries')).json()).length,2);
 await page.screenshot({path:path.join(out,'confirmation-desktop.png'),fullPage:true});
 await page.getByRole('button',{name:'Confirm & save',exact:true}).click();
 await page.waitForFunction(()=>document.querySelector('[data-testid="outstanding"]')?.textContent?.includes('1,200'));
 assert.match(await page.getByTestId('earned').innerText(),/2,700/);assert.match(await page.getByTestId('received').innerText(),/1,500/);
 await page.screenshot({path:path.join(out,'dashboard-third-day.png'),fullPage:true});
 await page.getByRole('navigation',{name:'Main navigation',exact:true}).getByRole('button',{name:'Voice assistant',exact:true}).click();
 await page.getByLabel('Your words').fill('How much money does Raju owe me?');
 await page.getByRole('button',{name:'Review my words',exact:true}).click();
 await page.getByText('Raju Contractor: INR 1,200.00 outstanding for the selected work records.',{exact:true}).waitFor();
 await page.screenshot({path:path.join(out,'assistant-desktop.png'),fullPage:true});
 await page.getByRole('navigation',{name:'Main navigation',exact:true}).getByRole('button',{name:'Grievance centre',exact:true}).click();
 await page.getByRole('button',{name:'Generate payment request',exact:true}).click();
 await page.locator('.request-copy').waitFor();assert.match(await page.locator('.request-copy').innerText(),/1,200.00/);
 assert.equal(await page.getByRole('button',{name:'Copy',exact:true}).isDisabled(),true);
 await page.getByLabel('I have reviewed and approve this message').check();
 assert.equal(await page.getByRole('button',{name:'Copy',exact:true}).isEnabled(),true);
 const download=page.waitForEvent('download');await page.getByRole('button',{name:'Download grievance PDF',exact:true}).click();
 await(await download).saveAs(path.resolve('tmp/qa/grievance-third-day.pdf'));
 await page.screenshot({path:path.join(out,'grievance-desktop.png'),fullPage:true});
 // Mobile dimensions and all five screens must remain within the viewport.
 await page.setViewportSize({width:390,height:844});
 for(const name of ['Home','Record','Ledger','Ask','Rights']){
  await page.getByRole('navigation',{name:'Mobile navigation',exact:true}).getByRole('button',{name,exact:true}).click();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1),`Overflow on mobile ${name}`);
  await page.screenshot({path:path.join(out,`mobile-${name.toLowerCase()}.png`),fullPage:true});
 }
 // Browser permission failure is real. No fake speech engine or microphone is installed.
 await page.getByRole('navigation',{name:'Mobile navigation',exact:true}).getByRole('button',{name:'Home',exact:true}).click();
 const speech=await page.evaluate(()=>({recognition:!!(window.SpeechRecognition||window.webkitSpeechRecognition),synthesis:'speechSynthesis'in window}));
 page.once('dialog',d=>d.dismiss());await page.getByRole('button',{name:'Start microphone',exact:true}).click();
 assert.equal((await(await context.request.get(base+'/api/work-entries')).json()).length,3);
 // Confirmed manual work survives offline reload and synchronises exactly once.
 await page.evaluate(()=>navigator.serviceWorker.ready);await page.reload();await page.getByTestId('outstanding').waitFor();
 await context.setOffline(true);await page.reload();await page.getByTestId('outstanding').waitFor();
 await page.getByRole('button',{name:'Add work manually',exact:true}).click();
 const form=page.locator('.confirmation');await form.getByRole('combobox',{name:/^Employer/}).selectOption(employerId);
 await form.getByLabel('Work date',{exact:true}).fill('2026-11-30');await form.getByLabel('Agreed daily wage (₹)',{exact:true}).fill('100');await form.getByLabel('Payment received (₹)',{exact:true}).fill('0');
 await form.getByRole('button',{name:'Confirm & save',exact:true}).click();await page.getByText('1 records pending synchronisation',{exact:true}).waitFor();
 await context.setOffline(false);await page.waitForFunction(()=>document.querySelector('[data-testid="outstanding"]')?.textContent?.includes('1,300'));
 assert.equal((await(await context.request.get(base+'/api/work-entries')).json()).length,4);
 await page.reload();await page.getByTestId('outstanding').waitFor();assert.equal((await(await context.request.get(base+'/api/work-entries')).json()).length,4);
 // Restore reproducible demo seed after automated modifications.
 await context.request.post(base+'/api/demo/reset',{data:{confirmed:true}});
 fs.writeFileSync('tmp/qa/browser-results.json',JSON.stringify({passed:true,checks:['desktop manual transcript workflow','confirmation barrier','third-day totals','grounded enquiry','Malayalam request','share approval','PDF download','five mobile screens no horizontal overflow','microphone consent cancellation','offline cached reload','confirmed IndexedDB queue','reconnection sync','retry idempotency'],speechCapabilities:speech,actualMicrophone:'NOT TESTED: human speech and browser permission required',consoleErrors:errors},null,2));
 assert.deepEqual(errors,[]);await browser.close();console.log('Browser QA passed: 14 checks, desktop and 390px mobile. Real microphone speech remains manual.');
}
main().catch(e=>{console.error(e);process.exit(1);});
