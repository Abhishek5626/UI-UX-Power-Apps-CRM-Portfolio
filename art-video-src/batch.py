# Makes the next missing section clip(s) on the free server until the daily quota runs out. Run: python batch.py
import json,os,subprocess,urllib.request,sys
S="Static locked-off camera, no zoom. A classical oil painting gently comes alive. ";T=" Nothing new appears, no birds, no people. Same painted brushwork, same colours, same composition. Slow, subtle, natural motion."
Q=[('wk',"The long green meadow grass sways in waves in the wind. The rain clouds drift slowly and the shafts of light shift across the meadow. Water in the small pools ripples."),
 ('tm',"The clouds drift slowly across the pale sky. Gentle ripples move over the calm lake and the reflections shimmer. Leaves on the trees stir in a light breeze. Thin haze drifts along the far shore."),
 ('pr',"The large pink and gold clouds drift and billow slowly across the sky, their light shifting. The dark hills below stay still."),
 ('ab',"The leaves of the large tree and the smaller trees rustle and sway in a light breeze. Warm hazy light shifts slowly. Grass stirs."),
 ('hs',"The clouds drift slowly and their shadows move across the green marsh. The marsh grass sways in the wind, the tree's leaves rustle, water in the creek ripples."),
 ('ct',"The low sun glows and its light shimmers on the marsh water. Marsh grass sways gently, thin mist drifts over the wetland, clouds drift slowly."),

 ('sf',"The clouds drift slowly across the sky and the sunbeams shift. The small canoe glides slowly across the lake. Light sparkles and ripples on the water. Thin mist drifts along the far hills.")]
d=json.load(open('../public/art-picks.json',encoding='utf8'))['applied_to_sections'];out='../public/studio/art-video/'
for k,p in Q:
    if os.path.exists(out+k+'.mp4'): continue
    if not os.path.exists(k+'.jpg'):
        u=f"https://upload.wikimedia.org/wikipedia/commons/thumb/{d[k]}/1280px-{d[k].split('/')[-1]}"
        open(k+'.jpg','wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'portfolio-preview/1.0 (local design test)'}),timeout=40).read())
    r=subprocess.run([sys.executable,'gen.py',k,S+p+T],capture_output=True,text=True).stdout.strip();print(r[:160])
    if ' ok ' not in r: break  # quota used up for today; the next run carries on from here
    subprocess.run(['ffmpeg','-v','error','-y','-i',k+'_i2v.mp4','-filter_complex',"[0:v]split[a][b];[b]trim=start_frame=1:end_frame=80,reverse,setpts=PTS-STARTPTS[r];[a][r]concat=n=2:v=1,format=yuv420p",'-an','-c:v','libx264','-crf','24','-preset','slow','-movflags','+faststart',out+k+'.mp4'])
    subprocess.run(['ffmpeg','-v','error','-y','-i',k+'_i2v.mp4','-frames:v','1','-q:v','3',out+k+'.jpg'])
print('done:',sorted(f for f in os.listdir(out) if f.endswith('.mp4')))
