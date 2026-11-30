// Real model inference on a synthetic prerecorded fixture; NOT a microphone test.
const fs=require('node:fs');const path=require('node:path');
const {chromium}=require(path.join(process.env.RUNTIME_NODE_MODULES,'playwright'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try {
 const page=await browser.newPage();
 page.on('console',m=>console.log(m.text()));
 await page.goto(process.env.APP_URL||'http://127.0.0.1:4173');
 const asset=fs.readdirSync('frontend/dist/assets').find(n=>n.startsWith('localSpeech.worker-'));
 const bytes=fs.readFileSync(process.env.AUDIO_FIXTURE||'tmp/qa/speech-fixture.f32');
 const audio=Array.from(new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4));
 const result=await page.evaluate(({asset,audio})=>new Promise((resolve,reject)=>{
  const worker=new Worker('/assets/'+asset,{type:'module'});
  const timer=setTimeout(()=>{worker.terminate();reject(new Error('Inference timeout'));},240000);
  worker.onerror=e=>{clearTimeout(timer);worker.terminate();reject(new Error(e.message));};
  worker.onmessage=({data})=>{
   if(data.status==='ready')worker.postMessage({action:'transcribe',audio:new Float32Array(audio),language:'en-IN'});
   if(data.status==='complete'||data.status==='error'){clearTimeout(timer);worker.terminate();resolve(data);}
  };
  worker.postMessage({action:'load',language:'en-IN'});
 }),{asset,audio});
 console.log(JSON.stringify(result));
 if(result.status!=='complete'||!result.text)process.exitCode=1;
 if(process.env.EXPECTED_TEXT&&!result.text?.toLowerCase().includes(process.env.EXPECTED_TEXT.toLowerCase()))process.exitCode=1;
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
