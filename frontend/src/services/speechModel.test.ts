import {expect,it} from 'vitest';
import {speechModel} from './speechModel';
it('uses pinned English model only for English, preserving multilingual recognition',()=>{
 expect(speechModel('en-IN').id).toBe('onnx-community/whisper-base.en');
 for(const lang of ['hi-IN','bn-IN','ml-IN','ta-IN'])expect(speechModel(lang).englishOnly).toBe(false);
 expect(speechModel('en-IN').revision).toMatch(/^[a-f0-9]{40}$/);
});
