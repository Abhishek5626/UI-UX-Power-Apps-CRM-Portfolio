# Makes every missing section clip on this PC with Wan2GP (Wan 2.2 I2V 14B Lightning, ~11 min a clip). Run: python local_batch.py
import json,os,subprocess,urllib.request,glob,time
W='C:/Users/Kuki/tools/Wan2GP';out='../public/studio/art-video/'
src=open('batch.py',encoding='utf8').read();ns={};exec(src[src.index('S="'):src.index('d=json')],ns)  # same prompts as the free-server queue
d=json.load(open('../public/art-picks.json',encoding='utf8'))['applied_to_sections']
NEG="camera movement, zoom, pan, new objects, people, birds, text, overexposed, blurry, low quality, morphing, photo, 3d render"
for k,p in ns['Q']:
    if os.path.exists(out+k+'.mp4'): continue
    if not os.path.exists(k+'.jpg'):
        u=f"https://upload.wikimedia.org/wikipedia/commons/thumb/{d[k]}/1280px-{d[k].split('/')[-1]}"
        open(k+'.jpg','wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'portfolio-preview/1.0 (local design test)'}),timeout=60).read())
    job=dict(model_type='i2v_2_2_Enhanced_Lightning_v2',prompt=ns['S']+p+ns['T'],negative_prompt=NEG,image_prompt_type='S',image_start=os.path.abspath(k+'.jpg').replace('\\','/'),resolution='832x480',video_length=81,num_inference_steps=4,guidance_scale=1,guidance2_scale=1,guidance_phases=2,switch_threshold=900,flow_shift=5,seed=42)
    json.dump(job,open(f'{W}/job_{k}.json','w'));od=f'{W}/out_{k}';os.makedirs(od,exist_ok=True);t=time.time()
    r=subprocess.run([W+'/venv/Scripts/python.exe','wgp.py','--process',f'job_{k}.json','--output-dir',od,'--profile','4'],cwd=W,stdout=open(f'{W}/run_{k}.log','w'),stderr=subprocess.STDOUT)
    v=sorted(glob.glob(od+'/*.mp4'))
    if not v: print(k,'FAILED',r.returncode,flush=True);continue
    n=int(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0','-select_streams','v:0',v[-1]],capture_output=True,text=True).stdout.strip() or 81)
    subprocess.run(['ffmpeg','-v','error','-y','-i',v[-1],'-filter_complex',f"[0:v]split[a][b];[b]trim=start_frame=1:end_frame={n-1},reverse,setpts=PTS-STARTPTS[r];[a][r]concat=n=2:v=1,format=yuv420p",'-an','-c:v','libx264','-crf','24','-preset','slow','-movflags','+faststart',out+k+'.mp4'])
    subprocess.run(['ffmpeg','-v','error','-y','-i',v[-1],'-frames:v','1','-q:v','3',out+k+'.jpg'])
    print(k,'ok',round((time.time()-t)/60,1),'min',flush=True)
print('done:',sorted(f for f in os.listdir(out) if f.endswith('.mp4')),flush=True)
