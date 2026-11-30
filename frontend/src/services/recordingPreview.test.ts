import {expect,it,vi,afterEach} from 'vitest';
import {recordingPreview} from './recordingPreview';
afterEach(()=>vi.restoreAllMocks());
it('retains no playback URL without explicit consent',()=>{
 const create=vi.spyOn(URL,'createObjectURL');
 expect(recordingPreview().replace(new Blob(['audio']),false)).toBe('');expect(create).not.toHaveBeenCalled();
});
it('revokes previous audio on replacement, consent removal and cleanup',()=>{
 vi.spyOn(URL,'createObjectURL').mockReturnValueOnce('blob:first').mockReturnValueOnce('blob:second');
 const revoke=vi.spyOn(URL,'revokeObjectURL').mockImplementation(()=>{});const preview=recordingPreview();
 preview.replace(new Blob(['one']),true);preview.replace(new Blob(['two']),true);
 expect(revoke).toHaveBeenCalledWith('blob:first');preview.replace(new Blob(),false);
 expect(revoke).toHaveBeenCalledWith('blob:second');preview.clear();expect(revoke).toHaveBeenCalledTimes(2);
});
