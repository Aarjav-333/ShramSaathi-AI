import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import {readFileSync,readdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const runtime=fileURLToPath(new URL('./node_modules/onnxruntime-web/dist/',import.meta.url));
export default defineConfig({ plugins:[react(),tailwindcss(),{
 name:'local-speech-runtime',
 configureServer(server){server.middlewares.use('/speech-runtime/',(req,res,next)=>{const name=(req.url||'').split('?')[0];if(!/^ort-wasm[\w.-]*\.(wasm|mjs)$/.test(name))return next();try{res.setHeader('Content-Type',name.endsWith('.wasm')?'application/wasm':'text/javascript');res.end(readFileSync(runtime+name));}catch{next();}});},
 generateBundle(){for(const name of readdirSync(runtime).filter(n=>/^ort-wasm.*\.(wasm|mjs)$/.test(n)))this.emitFile({type:'asset',fileName:'speech-runtime/'+name,source:readFileSync(runtime+name)});}
}], worker:{format:'es'}, server:{proxy:{'/api':'http://127.0.0.1:3000'}} });
