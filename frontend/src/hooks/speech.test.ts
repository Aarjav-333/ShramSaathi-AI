import {afterEach,describe,expect,it,vi} from 'vitest';
import {speak} from './useVoice';
// Browser event doubles test our control flow, not real speech performance.
afterEach(()=>{vi.unstubAllGlobals();vi.useRealTimers();});
function setup(){
 const engine={getVoices:()=>[{lang:'en-IN',name:'Test voice'}],cancel:vi.fn(),speak:vi.fn()};
 vi.stubGlobal('window',{speechSynthesis:engine});vi.stubGlobal('speechSynthesis',engine);
 vi.stubGlobal('SpeechSynthesisUtterance',class{constructor(public text:string){}});
 return engine;
}
describe('truthful speech feedback',()=>{
 it('waits for playback to finish before reporting spoken',async()=>{
  const engine=setup();let done=false;const result=speak('Hello','en-IN',false).then(r=>{done=true;return r;});
  await Promise.resolve();expect(done).toBe(false);
  engine.speak.mock.calls[0][0].onend();expect(await result).toContain('Spoken with browser voice');
 });
 it('reports playback errors rather than success',async()=>{
  const engine=setup();const result=speak('Hello','en-IN',false);engine.speak.mock.calls[0][0].onerror();
  expect(await result).toContain('failed or was interrupted');
 });
 it('does not claim unsupported language output',async()=>{
  const engine=setup();expect(await speak('Hello','ml-IN',false)).toContain('No installed voice');expect(engine.speak).not.toHaveBeenCalled();
 });
 it('times out stalled playback',async()=>{
  vi.useFakeTimers();const engine=setup();const result=speak('Hello','en-IN',false);await vi.advanceTimersByTimeAsync(15000);
  expect(await result).toContain('did not finish');expect(engine.cancel).toHaveBeenCalledTimes(2);
 });
});
