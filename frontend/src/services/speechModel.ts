export function speechModel(language:string){
 return language==='en-IN'
  ? {id:'onnx-community/whisper-base.en',revision:'51eefc0af78b103839eda9e7e4f4186acc6517fe',label:'Whisper Base English',englishOnly:true}
  : {id:'onnx-community/whisper-tiny',revision:'ff4177021cc41f7db950912b73ea4fdf7d01d8e7',label:'Whisper Tiny multilingual',englishOnly:false};
}
