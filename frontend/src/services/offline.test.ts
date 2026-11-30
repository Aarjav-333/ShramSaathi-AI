import 'fake-indexeddb/auto';
import {beforeEach,expect,it,vi} from 'vitest';
import {queue,queued,clearLocal,syncQueue} from './offline';
beforeEach(async()=>{await clearLocal();vi.stubGlobal('navigator',{onLine:true});});
it('keeps a confirmed record across retries and marks it synchronised',async()=>{
 const item={id:'client-unique',kind:'work' as const,payload:{client_generated_id:'client-unique',confirmed:true},status:'pending synchronisation' as const};
 await queue(item);expect(await queued()).toHaveLength(1);
 vi.stubGlobal('fetch',vi.fn().mockRejectedValue(new Error('Offline')));
 await expect(syncQueue()).rejects.toThrow('Offline');expect((await queued())[0].status).toBe('pending synchronisation');
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({results:[{client_generated_id:item.id,status:'synchronised',duplicate:true}]})}));
 await syncQueue();expect((await queued())[0].status).toBe('synchronised');
});
