// Browser engines can end a session after silence, even in continuous mode.
// Restart within one consented recording, retaining only finalized segments.
export function browserRecording(Engine:any,language:string,callbacks:{
 text:(text:string,final:boolean)=>void;status:(text:string)=>void;
 error:(text:string)=>void;ended:()=>void;
},limitMs=90000){
 let engine:any;let wanted=true;let disposed=false;let completed=false;
 let committed='';let segment='';let restarts=0;
 let restartTimer:ReturnType<typeof setTimeout>|undefined;
 let deadline:ReturnType<typeof setTimeout>|undefined;
 let finishing:ReturnType<typeof setTimeout>|undefined;
 const join=(a:string,b:string)=>[a,b].filter(Boolean).join(' ').trim();
 const finish=()=>{if(completed||disposed)return;completed=true;wanted=false;clearTimeout(deadline);clearTimeout(restartTimer);clearTimeout(finishing);callbacks.ended();};
 function stop(){wanted=false;clearTimeout(restartTimer);clearTimeout(deadline);if(!engine){finish();return;}finishing=setTimeout(finish,1500);try{engine.stop();}catch{finish();}}
 function begin(){
  if(!wanted||disposed)return;
  segment='';engine=new Engine();engine.lang=language;engine.continuous=true;engine.interimResults=true;
  engine.onresult=(event:any)=>{
   if(disposed||completed)return;
   const results=Array.from(event.results as ArrayLike<{isFinal:boolean;[key:number]:{transcript:string}}>);
   segment=results.filter(r=>r.isFinal).map(r=>r[0].transcript.trim()).join(' ');
   const visible=results.map(r=>r[0].transcript.trim()).join(' ');
   callbacks.text(join(committed,visible),results.every(r=>r.isFinal));
   callbacks.status('Listening · tap Stop when you finish');
   if(segment)restarts=0;
  };
  engine.onerror=(event:any)=>{
   if(disposed)return;
   if(event.error==='no-speech')return;
   wanted=false;
   callbacks.error(`Browser speech error: ${event.error}. Check microphone permission and connectivity, or use manual entry.`);
   finish();
  };
  engine.onend=()=>{
   if(disposed||completed)return;
   committed=join(committed,segment);segment='';engine=null;
   if(!wanted){callbacks.status(committed?'Browser transcript ready':'No speech captured. Try again or type your words.');finish();return;}
   if(++restarts>5){callbacks.status('No speech detected. Tap the microphone to try again.');finish();return;}
   callbacks.status('Listening paused · reconnecting microphone…');
   restartTimer=setTimeout(begin,250);
  };
  try{engine.start();callbacks.status('Listening · tap Stop when you finish (90 seconds maximum)');}
  catch{callbacks.error('Could not start browser speech. Try again or type your transcript.');finish();}
 }
 return{
  start(){deadline=setTimeout(()=>{callbacks.status('Recording limit reached · finishing transcript');stop();},limitMs);begin();},
  stop,
  abort(){disposed=true;wanted=false;clearTimeout(restartTimer);clearTimeout(deadline);clearTimeout(finishing);engine?.abort();}
 };
}
