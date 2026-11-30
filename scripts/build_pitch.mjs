// Editable local PPTX and PDF required by the submission brief. Uses bundled Artifact Tool.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.cwd(), modules=process.env.RUNTIME_NODE_MODULES;
if(!modules)throw new Error('Set RUNTIME_NODE_MODULES to the bundled runtime node_modules directory.');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(modules,'@oai/artifact-tool/dist/artifact_tool.mjs')).href);
const out=path.join(root,'submission'),tmp=path.join(root,'tmp/pitch');await fs.mkdir(out,{recursive:true});await fs.mkdir(tmp,{recursive:true});
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const C={teal:'#154B45',ivory:'#FAF8F2',orange:'#B75A31',muted:'#657568',green:'#536E49',line:'#D8DFD1'};
const sources={market:'https://www.ilo.org/sites/default/files/2024-08/India%20Employment%20-%20web_8%20April.pdf',stt:'https://docs.sarvam.ai/api-reference/speech-to-text/transcribe',tts:'https://docs.sarvam.ai/api-reference/text-to-speech/convert',translate:'https://docs.sarvam.ai/api-reference/text/translate-text',gemini:'https://ai.google.dev/gemini-api/docs/models/gemini-3-flash-preview'};
const slides=[];
function slide(title,{dark=false,kicker='',note=''}={}){
 const s=deck.slides.add();s.background.fill=dark?C.teal:C.ivory;const d={title,dark,kicker,note,texts:[],images:[],boxes:[]};slides.push(d);
 if(kicker)txt(s,kicker,64,42,1150,30,14,dark?'#DDB68A':C.orange,true);
 if(title)txt(s,title,64,96,1150,100,43,dark?C.ivory:C.teal,true);
 txt(s,'ShramSaathi AI',64,666,700,24,12,dark?'#C4D4C0':C.muted);
 txt(s,String(slides.length).padStart(2,'0')+' / 10',1132,666,84,24,12,dark?'#C4D4C0':C.muted);
 s.speakerNotes.text=note;
 return s;
}
function txt(s,value,x,y,w,h,size=25,color=C.teal,bold=false){
 const shape=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 shape.text=value;shape.text.style={fontFamily:'Arial',fontSize:size,color,bold,verticalAlignment:'top',wrap:true};
 slides.at(-1).texts.push({value,x,y,w,h,size,color,bold});return shape;
}
function box(s,value,x,y,w,h,{fill='#EAF0E3',size=23,color=C.teal}={}){
 const shape=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill:C.line,width:1}});
 shape.text=value;shape.text.style={fontFamily:'Arial',fontSize:size,color,alignment:'center',verticalAlignment:'middle'};
 slides.at(-1).boxes.push({value,x,y,w,h,fill,size,color});return shape;
}
async function picture(s,file,x,y,w,h){
 const b=await fs.readFile(path.join(root,file));s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:'Actual ShramSaathi AI application screenshot',fit:'contain',position:{left:x,top:y,width:w,height:h}});
 slides.at(-1).images.push({file,x,y,w,h});
}

let s=slide('',{dark:true,kicker:'WISPR FLOW × SCALER  /  BUILD FOR BHARAT'});
txt(s,'ShramSaathi AI',64,170,1120,100,76,C.ivory,true);
txt(s,'Your Voice. Your Work. Your Rights.',68,293,1100,65,34,'#E9C397');
txt(s,'A voice-first wage companion\nfor India’s informal workers.',68,410,980,110,34,'#DAE5D5');
txt(s,'Livelihoods and Small Business',68,580,980,35,19,'#C4D4C0');

s=slide('Work happens. The record often doesn’t.',{kicker:'THE PROBLEM'});
txt(s,'A spoken promise is hard to track\nwhen wages arrive in parts.',64,222,1060,110,38,C.teal,true);
const problems=[['Verbal agreements','Dates, hours and rates can be forgotten.'],['Partial or late wages','Workers need a clear running balance.'],['Language barriers','A worker and contractor may speak different languages.'],['Limited documentation','Preparing a payment request can take time and help.']];
problems.forEach((p,i)=>{const y=365+i*65;txt(s,p[0],64,y,300,30,23,C.orange,true);txt(s,p[1],390,y,800,42,23);});

s=slide('A work companion built around voice.',{kicker:'THE SOLUTION',note:'Screenshot: actual locally running application, fictional Rahim demo. Browser recognition availability is not proof of accuracy. Human microphone test remains required.'});
txt(s,'Speak in a familiar language.\nReview a simple record.\nKnow what remains unpaid.',64,226,510,185,32,C.teal,true);
txt(s,'Five transcript languages.\nA visible manual fallback.\nThe worker confirms every financial change.',64,450,500,135,24,C.muted);
await picture(s,'docs/screenshots/dashboard-desktop.png',620,190,596,445);

s=slide('Voice to grievance, with a confirmation step.',{kicker:'PRODUCT WORKFLOW'});
const flow=[['Speak','Browser speech or Sarvam'],['Review','Validated draft + worker edits'],['Save','Atomic work and payment'],['Calculate','Deterministic integer paise'],['Request','Multilingual payment reminder'],['Document','Downloadable grievance PDF']];
flow.forEach((f,i)=>{const x=64+(i%3)*398,y=225+Math.floor(i/3)*190;box(s,f[0],x,y,350,73,{size:28});txt(s,f[1],x,y+89,350,70,22,C.muted);});
txt(s,'Enquiries read the database. An AI model never calculates the balance.',64,602,1140,35,22,C.orange,true);

s=slide('A large need. A focused first pilot.',{kicker:'TARGET USERS & MARKET OPPORTUNITY',note:'ILO / Institute for Human Development, India Employment Report 2024, executive summary: nearly 90% informally employed and nearly 82% in informal sector. Source '+sources.market+'. This is national context, not an addressable market or adoption estimate. Proposed pilot is not an existing partnership.'});
txt(s,'~90%',64,210,540,170,122,C.orange,true);
txt(s,'of India’s workforce was informally employed,\naccording to the India Employment Report 2024.',70,393,545,90,24);
txt(s,'Start in Kochi',710,220,480,60,34,C.teal,true);
txt(s,'Migrant construction workers\nDaily-wage labourers\nInformal workers with partial payments',710,309,470,150,26);
txt(s,'Proposed pilot: assisted onboarding through\nworker collectives and labour-support NGOs.\nNo partnerships or adoption are claimed.',710,496,470,108,22,C.muted);
txt(s,'Source: ILO & IHD, India Employment Report 2024, executive summary. National context, not a revenue forecast.',64,622,1150,30,13,C.muted);

s=slide('A practical record of unpaid work.',{kicker:'INNOVATION & DIFFERENTIATION',note:'Actual grievance centre screenshot. Hash chaining is tamper-evident, not tamper-proof. Entire-database rewriting and recomputation remain possible.'});
txt(s,'Voice-to-Grievance',64,220,540,52,33,C.teal,true);
txt(s,'One confirmed record powers the ledger,\npayment request and wage statement.',64,286,530,100,25);
txt(s,'Implemented',64,408,500,35,17,C.orange,true);
txt(s,'Exact wage arithmetic\nProtected employer balances\nCorrections with before/after history\nTamper-evident SHA-256 audit chain',64,457,540,160,24);
await picture(s,'docs/screenshots/grievance-desktop.png',670,197,546,442);

s=slide('One origin. A persistent financial core.',{kicker:'TECHNOLOGY & EXTERNAL DEPENDENCIES',note:Object.values(sources).slice(1).join('\n')+'\nProvider docs verified 30 November 2026; live API calls require keys and remain unverified.'});
box(s,'React + TypeScript\nVite + Tailwind',64,221,320,100);
box(s,'FastAPI + Pydantic\nServer validation',477,221,320,100);
box(s,'SQLite + SQLAlchemy\nPersistent Docker volume',890,221,326,100);
txt(s,'HTTP',395,251,75,30,17,C.muted);txt(s,'SQL',814,251,70,30,17,C.muted);
box(s,'IndexedDB + PWA\nConfirmed offline queue',64,403,320,100);
box(s,'Sarvam + Gemini\nOptional backend-only keys',477,403,320,100);
box(s,'WeasyPrint + Noto\nPDF wage statement',890,403,326,100);
txt(s,'Docker builds the frontend and serves everything on port 3000.',64,564,1140,40,26,C.teal,true);
txt(s,'Single-user demonstration. Authentication and production privacy controls are future work.',64,613,1140,30,18,C.muted);

s=slide('Service failures have visible fallbacks.',{kicker:'DEPENDENCY RISKS & FALLBACK STRATEGY'});
const rows=[['Speech unavailable','Browser recognition if supported, then manual entry'],['Extraction unavailable','Deterministic multilingual rules + editable review'],['Translation unavailable','Five predefined templates with database facts'],['Connectivity lost','Cached interface + confirmed manual IndexedDB queue'],['Service pricing changes','Configurable providers, bounded audio, no-key operation']];
rows.forEach((r,i)=>{txt(s,r[0],64,221+i*75,370,50,25,C.orange,true);txt(s,r[1],470,221+i*75,745,55,25);});
txt(s,'No simulated AI success. No claim of cloud speech working offline.',64,617,1150,30,20,C.muted);

s=slide('An assisted pilot before a public service.',{kicker:'PROPOSED LAUNCH & GROWTH'});
txt(s,'1   Listen with workers',64,222,440,50,29,C.orange,true);
txt(s,'Co-design the vocabulary and confirmation flow\nwith Bengali-speaking workers in Kerala.',550,222,650,80,26);
txt(s,'2   Run a consented pilot',64,350,440,50,29,C.orange,true);
txt(s,'Seek NGO and worker-collective participation.\nTest comprehension, speech and correction rates.',550,350,650,80,26);
txt(s,'3   Earn the right to scale',64,478,440,50,29,C.orange,true);
txt(s,'Add authentication, privacy review and backups.\nExpand languages and locations after field evidence.',550,478,650,80,26);
txt(s,'Proposed channels only. No signed partnerships, active users or recovered wages are claimed.',64,613,1150,32,18,C.muted);

s=slide('Measure clarity, access and preparation time.',{dark:true,kicker:'PROPOSED IMPACT & ROADMAP'});
txt(s,'What we will measure',64,226,600,50,32,C.ivory,true);
txt(s,'Confirmed records completed without help\nExtraction corrections by language\nWorker understanding of outstanding wages\nTime needed to prepare a grievance statement',64,305,1090,205,29,'#DAE5D5');
txt(s,'Next: human speech trials, secure profiles, independent audit anchoring and partner-led pilots.',64,548,1110,65,23,'#E9C397');
txt(s,'These are proposed metrics, not measured social outcomes.',64,622,1110,30,17,'#C4D4C0');

await fs.writeFile(path.join(root,'docs/PITCH_DECK_CONTENT.md'),'# Pitch deck content\n\n'+slides.map((d,i)=>`## Slide ${i+1}: ${d.title||'ShramSaathi AI'}\n\n${d.texts.filter(t=>t.y>90&&t.y<650).map(t=>t.value.replaceAll('\n','  \n')).join('\n\n')}\n\n${d.note?'Notes and sources: '+d.note:''}`).join('\n\n'));
await fs.writeFile(path.join(tmp,'content.json'),JSON.stringify(slides,null,2));
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const html='<!doctype html><html><head><meta charset="utf-8"><title>ShramSaathi AI Pitch Deck</title><style>@page{size:1280px 720px;margin:0}*{box-sizing:border-box}body{margin:0;background:#ddd;font-family:Arial,sans-serif}.slide{position:relative;width:1280px;height:720px;break-after:page;overflow:hidden}.slide:last-child{break-after:auto}.text{position:absolute;white-space:pre-wrap;line-height:1.17}.box{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;white-space:pre-wrap;border:1px solid #D8DFD1;line-height:1.4}img{position:absolute;object-fit:contain}@media screen{.slide{margin:20px auto;box-shadow:0 3px 20px #0002}}@media print{body{background:none}}</style></head><body>'+slides.map(d=>`<section class="slide" style="background:${d.dark?C.teal:C.ivory}">`+d.texts.map(t=>`<div class="text" style="left:${t.x}px;top:${t.y}px;width:${t.w}px;height:${t.h}px;font-size:${t.size}px;color:${t.color};font-weight:${t.bold?700:400}">${esc(t.value)}</div>`).join('')+d.boxes.map(b=>`<div class="box" style="left:${b.x}px;top:${b.y}px;width:${b.w}px;height:${b.h}px;font-size:${b.size}px;color:${b.color};background:${b.fill}">${esc(b.value)}</div>`).join('')+d.images.map(i=>`<img src="../${i.file}" alt="Actual application screenshot" style="left:${i.x}px;top:${i.y}px;width:${i.w}px;height:${i.h}px">`).join('')+'</section>').join('')+'</body></html>';
await fs.writeFile(path.join(out,'ShramSaathi_AI_Pitch_Deck.html'),html);
await (await PresentationFile.exportPptx(deck)).save(path.join(tmp,'candidate.pptx'));
console.log('Editable PPTX candidate and HTML created.');
for(let i=0;i<deck.slides.items.length;i++){
 const png=await deck.export({slide:deck.slides.items[i],format:'png',scale:1});await fs.writeFile(path.join(tmp,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
try{const pdf=await deck.export({format:'pdf'});await fs.writeFile(path.join(out,'ShramSaathi_AI_Pitch_Deck.pdf'),new Uint8Array(await pdf.arrayBuffer()));console.log('PDF exported.');}catch(e){console.log('Artifact PDF export unavailable; render editable HTML with browser print:',e.message);}
if(process.env.PRESENTATIONS_SKILL&&process.env.RUNTIME_PYTHON){
 const skill=process.env.PRESENTATIONS_SKILL;
 const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
 await finalizePresentation({workspaceDir:root,candidatePath:path.join(tmp,'candidate.pptx'),finalPath:path.join(out,'ShramSaathi_AI_Pitch_Deck.pptx'),pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],explicitTotalSlideCount:10,fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(tmp,'validation.json')});
 console.log('PPTX finalized.');
}
