import {env,pipeline} from '@huggingface/transformers';
import {speechModel} from './speechModel';
env.allowLocalModels=false;
env.useBrowserCache=true;
env.backends.onnx.wasm!.numThreads=1;
env.backends.onnx.wasm!.wasmPaths=self.location.origin+'/speech-runtime/';
const languages:Record<string,string>={'en-IN':'english','hi-IN':'hindi','bn-IN':'bengali','ml-IN':'malayalam','ta-IN':'tamil'};
let recognizer:any;
let modelId='';
const send=(value:unknown)=>(self as any).postMessage(value);
self.onmessage=async(event:MessageEvent)=>{
 const {action,audio,language}=event.data;
 const model=speechModel(language);
 try{
  if(!recognizer||modelId!==model.id){
   await recognizer?.dispose();recognizer=null;modelId=model.id;
   send({status:'loading',message:'Downloading the free speech model. First use may take several minutes…'});
   recognizer=await (pipeline as any)('automatic-speech-recognition',model.id,{
    revision:model.revision,device:'wasm',dtype:'q8',
    progress_callback:(p:any)=>{if(p.status==='progress')send({status:'loading',message:`Loading speech model: ${Math.round(p.progress||0)}% of ${p.file||'file'}`});}
   });
  }
  if(action==='load'){send({status:'ready'});return;}
  send({status:'processing',message:'Transcribing on this device…'});
  const result=await recognizer(audio,{...(model.englishOnly?{}:{language:languages[language],task:'transcribe'}),chunk_length_s:30,stride_length_s:5,return_timestamps:false});
  send({status:'complete',text:result.text?.trim()||''});
 }catch(error){send({status:'error',message:'On-device transcription could not finish. Check your connection for the first model download, or try browser speech. '+(error instanceof Error?error.message:'')});recognizer=null;}
};
