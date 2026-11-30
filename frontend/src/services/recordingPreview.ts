// Explicitly opted-in tab-memory playback only; never persist or upload audio.
export function recordingPreview(){
 let current='';
 const clear=()=>{if(current)URL.revokeObjectURL(current);current='';};
 return{clear,replace(blob:Blob,consent:boolean){clear();if(consent)current=URL.createObjectURL(blob);return current;}};
}
