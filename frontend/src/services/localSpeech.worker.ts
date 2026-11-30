import {env,pipeline} from '@huggingface/transformers';
env.allowLocalModels=false;
env.useBrowserCache=true;
env.backends.onnx.wasm!.numThreads=1;
env.backends.onnx.wasm!.wasmPaths=self.location.origin+'/speech-runtime/';
const languages:Record<string,string>={'en-IN':'english','hi-IN':'hindi','bn-IN':'bengali','ml-IN':'malayalam','ta-IN':'tamil'};
let recognizer:any;
const send=(value:unknown)=>(self as any).postMessage(value);
self.onmessage=async(event:MessageEvent)=>{
 const {action,audio,language}=event.data;
 try{
  if(!recognizer){
   send({status:'loading',message:'Downloading the free speech model. First use may take several minutes…'});
   recognizer=await (pipeline as any)('automatic-speech-recognition','onnx-community/whisper-tiny',{
    revision:'ff4177021cc41f7db950912b73ea4fdf7d01d8e7',device:'wasm',dtype:'q8',
    progress_callback:(p:any)=>{if(p.status==='progress')send({status:'loading',message:`Loading speech model: ${Math.round(p.progress||0)}% of ${p.file||'file'}`});}
   });
  }
  if(action==='load'){send({status:'ready'});return;}
  send({status:'processing',message:'Transcribing on this device…'});
  const result=await recognizer(audio,{language:languages[language]||'english',task:'transcribe',chunk_length_s:30,stride_length_s:5,return_timestamps:false});
  send({status:'complete',text:result.text?.trim()||''});
 }catch(error){send({status:'error',message:'On-device transcription could not finish. Check your connection for the first model download, or try browser speech. '+(error instanceof Error?error.message:'')});recognizer=null;}
};
