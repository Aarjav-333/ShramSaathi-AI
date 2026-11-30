import {useRef,useState,useEffect} from 'react';
import type {Language} from '../types';
import {api} from '../services/api';
import {browserRecording} from '../services/browserRecognition';
export const languages:Record<Language,string>={'bn-IN':'বাংলা · Bengali','hi-IN':'हिन्दी · Hindi','ml-IN':'മലയാളം · Malayalam','ta-IN':'தமிழ் · Tamil','en-IN':'English'};
const Recognition=()=> (window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;
export function useVoice(language:Language,sarvam:boolean,onText:(text:string,stamp:string,final:boolean)=>void){
 const onTextRef=useRef(onText);onTextRef.current=onText;
 const [status,setStatus]=useState('Ready to listen');const [listening,setListening]=useState(false);const [error,setError]=useState('');
 const active=useRef<any>(null);const stream=useRef<MediaStream|null>(null);const timer=useRef<ReturnType<typeof setTimeout>|null>(null);
 const clean=()=>{stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;if(timer.current)clearTimeout(timer.current);};
 useEffect(()=>()=>{if(active.current){active.current.onresult=null;active.current.onstop=null;active.current.abort?.();if(active.current.state==='recording')active.current.stop();}clean();},[]);
 function stop(){active.current?.stop();}
 async function start(forceBrowser=false){
  setError('');
  if(!navigator.onLine){setError('Cloud and browser speech are not available offline here. Use manual entry; no audio is stored.');return;}
  if(!window.confirm('Allow speech processing? Your browser or Sarvam may send audio to its speech service. This app does not retain recordings. Use fictional information only.'))return;
  const stamp=new Date().toISOString();
  if(sarvam&&!forceBrowser&&navigator.mediaDevices&&window.MediaRecorder){
   try{
    stream.current=await navigator.mediaDevices.getUserMedia({audio:true});
    const mime=['audio/webm;codecs=opus','audio/webm','audio/ogg;codecs=opus','audio/mp4'].find(m=>MediaRecorder.isTypeSupported(m));
    const rec=new MediaRecorder(stream.current,mime?{mimeType:mime}:undefined);active.current=rec;
    const chunks:BlobPart[]=[];
    rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
    rec.onstop=async()=>{
     clean();setListening(false);setStatus('Transcribing with Sarvam…');
     const form=new FormData();form.append('file',new Blob(chunks,{type:rec.mimeType}),'recording.webm');form.append('language',language);form.append('consent','true');
     try{const r=await fetch('/api/voice/transcribe',{method:'POST',body:form,signal:AbortSignal.timeout(40000)});const data=await r.json();if(!r.ok)throw new Error(data.error?.message||'Transcription failed');onText(data.text,stamp,true);setStatus('Sarvam transcript ready');}
     catch(e){setError((e as Error).message+' Try browser speech or enter the transcript.');setStatus('Transcription failed');}
     finally{chunks.length=0;active.current=null;}
    };
    rec.start();setListening(true);setStatus('Listening with Sarvam · maximum 25 seconds');timer.current=setTimeout(()=>{if(rec.state==='recording')rec.stop();},25000);
   }catch(e){clean();setListening(false);setError('Microphone unavailable or permission denied. Try browser speech or manual entry.');}
   return;
  }
  const Engine=Recognition();
  if(!Engine){setError('Speech recognition is unavailable in this browser. Try Chrome or Edge, or type your transcript below.');return;}
  const session=browserRecording(Engine,language,{
   text:(text,final)=>onTextRef.current(text,stamp,final),status:setStatus,error:setError,
   ended:()=>{setListening(false);active.current=null;}
  });
  active.current=session;setListening(true);session.start();
 }
 return{start,stop,status,listening,error,supported:!!Recognition()};
}
export async function speak(text:string,language:Language,sarvam:boolean):Promise<string>{
 let warning='';
 if(sarvam&&navigator.onLine){try{const result=await api('/voice/synthesize',{text,language});for(const audio of result.audios){await new Promise<void>((resolve,reject)=>{const a=new Audio('data:audio/wav;base64,'+audio);a.onended=()=>resolve();a.onerror=()=>reject(new Error('Audio unavailable'));a.play().catch(reject);});}return 'Spoken with Sarvam';}catch{warning='Sarvam unavailable. ';}}
 if(!('speechSynthesis'in window))return warning+'Speech output is unavailable. Please read the response.';
 const voices=speechSynthesis.getVoices();const voice=voices.find(v=>v.lang.toLowerCase().startsWith(language.slice(0,2)));
 if(!voice)return warning+'No installed voice matches this language. Please read the response.';
 speechSynthesis.cancel();
 return new Promise<string>(resolve=>{
  const u=new SpeechSynthesisUtterance(text);u.lang=language;u.voice=voice;u.rate=.9;
  let finished=false;
  const finish=(message:string)=>{if(finished)return;finished=true;clearTimeout(timeout);resolve(warning+message);};
  const timeout=setTimeout(()=>{finish('Speech playback did not finish. Please read the response or try again.');speechSynthesis.cancel();},Math.min(120000,Math.max(15000,text.length*100)));
  u.onend=()=>finish('Spoken with browser voice: '+voice.name);
  u.onerror=()=>finish('Speech playback failed or was interrupted. Please read the response or try again.');
  try{speechSynthesis.speak(u);}catch{finish('Speech playback could not start. Please read the response.');}
 });
}
