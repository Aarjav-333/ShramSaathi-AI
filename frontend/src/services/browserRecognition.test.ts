import {afterEach,beforeEach,describe,expect,it,vi} from 'vitest';
import {browserRecording} from './browserRecognition';
// Engine doubles verify restart/control semantics only; never speech accuracy.
class Engine{
 static instances:Engine[]=[];continuous=false;interimResults=false;lang='';
 onresult:any;onerror:any;onend:any;
 constructor(){Engine.instances.push(this);}
 start=vi.fn();stop=vi.fn(()=>this.onend());abort=vi.fn();
 result(text:string,final=true){this.onresult({results:[{0:{transcript:text},isFinal:final}]});}
}
beforeEach(()=>{vi.useFakeTimers();Engine.instances=[];});
afterEach(()=>vi.useRealTimers());
function setup(){const cb={text:vi.fn(),status:vi.fn(),error:vi.fn(),ended:vi.fn()};const session=browserRecording(Engine,'en-IN',cb);session.start();return{session,cb};}
describe('bounded continuous microphone session',()=>{
 it('uses continuous results and keeps listening after a phrase',()=>{const {session,cb}=setup();const e=Engine.instances[0];expect(e.continuous).toBe(true);e.result('I worked eight hours');expect(cb.ended).not.toHaveBeenCalled();session.abort();});
 it('retains phrases when the browser ends and restarts',async()=>{const {session,cb}=setup();Engine.instances[0].result('I worked eight hours');Engine.instances[0].onend();await vi.advanceTimersByTimeAsync(250);expect(Engine.instances).toHaveLength(2);Engine.instances[1].result('for Raju');expect(cb.text).toHaveBeenLastCalledWith('I worked eight hours for Raju',true);session.stop();expect(cb.ended).toHaveBeenCalledTimes(1);});
 it('does not restart after explicit stop',async()=>{const {session}=setup();session.stop();await vi.advanceTimersByTimeAsync(1000);expect(Engine.instances).toHaveLength(1);});
 it('stops safely between browser sessions',async()=>{const {session,cb}=setup();Engine.instances[0].onend();session.stop();await vi.advanceTimersByTimeAsync(1000);expect(Engine.instances).toHaveLength(1);expect(cb.ended).toHaveBeenCalledTimes(1);});
 it('does not loop on permission or network errors',async()=>{const {cb}=setup();Engine.instances[0].onerror({error:'not-allowed'});Engine.instances[0].onend();await vi.advanceTimersByTimeAsync(1000);expect(Engine.instances).toHaveLength(1);expect(cb.error).toHaveBeenCalled();});
 it('ends at the session time limit',async()=>{const {cb}=setup();await vi.advanceTimersByTimeAsync(90000);expect(Engine.instances[0].stop).toHaveBeenCalled();expect(cb.ended).toHaveBeenCalledTimes(1);});
 it('preserves finality without committing partial phrases across restarts',async()=>{const {session,cb}=setup();Engine.instances[0].result('yes but',false);expect(cb.text).toHaveBeenLastCalledWith('yes but',false);Engine.instances[0].onend();await vi.advanceTimersByTimeAsync(250);Engine.instances[1].result('cancel');expect(cb.text).toHaveBeenLastCalledWith('cancel',true);session.abort();});
});
