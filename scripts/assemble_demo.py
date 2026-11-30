import json
import subprocess
from pathlib import Path
segments=json.loads(Path('scripts/demo_segments.json').read_text(encoding='utf-8'))
source=json.loads(Path('tmp/video/source.json').read_text())['path']
def duration(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(p)]))
inputs=['ffmpeg','-y','-i',source]
filters=[]
for i,s in enumerate(segments,1):
    p=Path(f'tmp/video/narration-{s["start"]}.wav')
    actual=duration(p)
    if actual>s['end']-s['start']:
        rate=actual/(s['end']-s['start']-.5)
        chain=f'atempo={rate:.5f},'
    else:chain=''
    inputs+=['-i',str(p)]
    filters.append(f'[{i}:a]{chain}adelay={s["start"]*1000}|{s["start"]*1000}[a{i}]')
filters.append(''.join(f'[a{i}]' for i in range(1,len(segments)+1))+f'amix=inputs={len(segments)}:normalize=0,apad,atrim=duration=170[audio]')
def clock(t):return f'{int(t)//3600:02}:{int(t)//60%60:02}:{int(t)%60:02},000'
subtitles=[];idx=1
for s in segments:
    sentences=s['text'].split('. ')
    step=(s['end']-s['start'])/len(sentences)
    for j,line in enumerate(sentences):
        subtitles.append(f'{idx}\n{clock(s["start"]+j*step)} --> {clock(s["start"]+(j+1)*step)}\n{line.strip()}\n');idx+=1
Path('tmp/video/subtitles.srt').write_text('\n'.join(subtitles),encoding='utf-8')
Path('tmp/video/disclosure.txt').write_text('MANUAL TRANSCRIPT FALLBACK  |  Computer-generated narration  |  Live microphone verification pending',encoding='utf-8')
filters.append("[0:v]scale=1600:900,drawbox=x=0:y=0:w=iw:h=35:color=0x154B45:t=fill,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':textfile='tmp/video/disclosure.txt':fontcolor=white:fontsize=19:x=(w-tw)/2:y=7,subtitles='tmp/video/subtitles.srt':force_style='FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,BackColour=&HAA154B45,BorderStyle=3,Outline=1,Shadow=0,MarginV=16'[video]")
command=inputs+['-filter_complex',';'.join(filters),'-map','[video]','-map','[audio]','-t','170','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','submission/ShramSaathi_AI_Demo.mp4']
subprocess.run(command,check=True)
seconds=duration('submission/ShramSaathi_AI_Demo.mp4')
assert seconds<=180,seconds
print(f'Actual recording assembled: {seconds:.2f}s; manual transcript fallback visibly disclosed.')
