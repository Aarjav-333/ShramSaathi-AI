import {useEffect,useRef,useState} from 'react';
import type {Language} from '../types';
import {recordingPreview} from '../services/recordingPreview';
export function useLocalSpeech(language:Language,onText:(text:string,stamp:string)=>void,keepPreview=false){
 const preview=useRef(recordingPreview());const [previewUrl,setPreviewUrl]=useState('');
 const clearPreview=()=>{preview.current.clear();setPreviewUrl('');};
 useEffect(()=>{if(!keepPreview)clearPreview();},[keepPreview]);
 useEffect(()=>()=>preview.current.clear(),[]);
 const [status,setStatus]=useState('Free on-device model · first download required');
 const [error,setError]=useState('');const [listening,setListening]=useState(false);const [busy,setBusy]=useState(false);
 const worker=useRef<Worker|null>(null);const rec=useRef<MediaRecorder|null>(null);const stream=useRef<MediaStream|null>(null);
 const timer=useRef<ReturnType<typeof setTimeout>|null>(null);const stamp=useRef('');const callback=useRef(onText);callback.current=onText;
 const ready=useRef<string|false>(false);const pending=useRef<{resolve:()=>void;reject:(e:Error)=>void}|null>(null);
 const alive=useRef(true);
 const release=()=>{stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;if(timer.current)clearTimeout(timer.current);};
 function cancel(){worker.current?.terminate();worker.current=null;ready.current=false;pending.current?.reject(new Error('Cancelled'));pending.current=null;if(rec.current){rec.current.onstop=null;if(rec.current.state==='recording')rec.current.stop();}rec.current=null;release();setBusy(false);setListening(false);setStatus('Stopped. No recording retained.');}
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;worker.current?.terminate();pending.current?.reject(new Error('Cancelled'));if(rec.current){rec.current.onstop=null;if(rec.current.state==='recording')rec.current.stop();}release();};},[]);
 async function prepare(){
  if(ready.current===language)return;
  if(!window.confirm('Download the free Whisper speech model and runtime (roughly 120 MB for English; smaller for other languages) to this device? No API key or paid service is used. Audio is processed on this device and is never uploaded. Accuracy varies; review every transcript.'))throw new Error('Model download cancelled.');
  setBusy(true);
  worker.current?.terminate();
  worker.current=new Worker(new URL('../services/localSpeech.worker.ts',import.meta.url),{type:'module'});
  worker.current.onerror=()=>{pending.current?.reject(new Error('Speech runtime failed to load. Try browser speech.'));pending.current=null;setError('Speech runtime failed to load. Try browser speech.');setBusy(false);};
  worker.current.onmessage=({data})=>{
   if(!alive.current)return;
   if(data.status==='ready'){ready.current=language;pending.current?.resolve();pending.current=null;setStatus('On-device model ready');}
   else if(data.status==='complete'){setBusy(false);if(data.text){callback.current(data.text,stamp.current);setStatus('On-device Whisper transcript · review carefully');}else setError('No words recognised. Try a shorter, clear recording.');}
   else if(data.status==='error'){ready.current=false;pending.current?.reject(new Error(data.message));pending.current=null;setBusy(false);setError(data.message);}
   else setStatus(data.message);
  };
  await new Promise<void>((resolve,reject)=>{pending.current={resolve,reject};worker.current!.postMessage({action:'load',language});});
 }
 async function transcribe(blob:Blob){
  const target=worker.current;
  setBusy(true);setStatus('Preparing audio on this device…');
  const context=new AudioContext();
  try{
   const decoded=await context.decodeAudioData(await blob.arrayBuffer());
   if(decoded.duration>65)throw new Error('Use an audio clip of 60 seconds or less.');
   const offline=new OfflineAudioContext(1,Math.ceil(decoded.duration*16000),16000);
   const source=offline.createBufferSource();source.buffer=decoded;source.connect(offline.destination);source.start();
   const rendered=await offline.startRendering();const audio=rendered.getChannelData(0);
   if(!alive.current||!target||worker.current!==target)return;
   let energy=0;for(const sample of audio)energy+=sample*sample;
   if(audio.length<8000||Math.sqrt(energy/audio.length)<0.001)throw new Error('No clear audio detected. Check your microphone and speak again.');
   target.postMessage({action:'transcribe',audio,language},[audio.buffer]);
  }finally{await context.close();}
 }
 async function start(){
  setError('');
  try{
   await prepare();if(!alive.current)return;setBusy(false);
   if(!window.confirm('Allow microphone recording for on-device transcription? '+(keepPreview?'You opted to keep audio in this tab for playback until cleared, replaced or you leave this screen.':'Audio stays in memory and is deleted after processing.')+' Use fictional information.'))return;
   clearPreview();window.speechSynthesis?.cancel();
   stream.current=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}});
   stamp.current=new Date().toISOString();const chunks:BlobPart[]=[];
   const recorder=new MediaRecorder(stream.current);rec.current=recorder;
   recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
   recorder.onstop=async()=>{release();setListening(false);const blob=new Blob(chunks,{type:recorder.mimeType});setPreviewUrl(preview.current.replace(blob,keepPreview));try{await transcribe(blob);}catch(e){setError((e as Error).message);setBusy(false);}finally{chunks.length=0;rec.current=null;}};
   recorder.start();setListening(true);setStatus('Recording locally · tap Stop when finished (60 seconds maximum)');
   timer.current=setTimeout(()=>{if(recorder.state==='recording')recorder.stop();},60000);
  }catch(e){release();if(alive.current){setError((e as Error).message);setBusy(false);setListening(false);}}
 }
 return{start,stop:()=>{if(rec.current?.state==='recording')rec.current.stop();},cancel:()=>{clearPreview();cancel();},status,error,listening,busy,previewUrl,clearPreview};
}
