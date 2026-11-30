import {describe,it,expect} from 'vitest';
import {confirmationCommand} from './confirmationCommand';
describe('financial speech confirmation boundary',()=>{
 it('rejects interim commands even when they sound affirmative',()=>{
  for(const word of ['confirm','yes','हाँ','হ্যাঁ','അതെ','ஆம்'])expect(confirmationCommand(word,false)).toBeNull();
 });
 it('accepts exact completed commands in supported languages',()=>{
  for(const word of ['Confirm.','yes','हाँ','হ্যাঁ','അതെ','ஆம்'])expect(confirmationCommand(word,true)).toBe('confirm');
  for(const word of ['cancel','रद्द','বাতিল','റദ്ദാക്കുക','ரத்து'])expect(confirmationCommand(word,true)).toBe('cancel');
 });
 it('rejects negation and longer uncertain sentences',()=>{
  for(const text of ['yes but do not save','do not confirm','maybe yes','cancel that no save',''])expect(confirmationCommand(text,true)).toBeNull();
 });
});
