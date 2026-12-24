# free image-to-video via a public Wan 2.2 Hugging Face Space; usage: python gen.py name "prompt" [seed]
import sys,shutil,time
from gradio_client import Client,handle_file
name,prompt=sys.argv[1],sys.argv[2];seed=int(sys.argv[3]) if len(sys.argv)>3 else 42
NEG="camera movement, zoom, pan, camera shake, new objects, people, text, subtitles, overexposed, garish colours, blurry details, worst quality, low quality, JPEG artifacts, deformed, morphing, photo, 3d render"
c=Client("Saravutw/WAN2.2_I2V_LIGHTNING_4-8step_custom",verbose=False);t=time.time()
try:
    out=c.predict(input_image=handle_file(name+'.jpg'),last_image=None,prompt=prompt,negative_prompt=NEG,steps=6,duration_seconds=5,guidance_scale=1,guidance_scale_2=1,seed=seed,randomize_seed=False,quality=6,scheduler="UniPCMultistep",flow_shift=3.0,frame_multiplier=16,safe_mode=True,video_component=True,api_name="/generate_video")
    v=out[0];p=v['video'] if isinstance(v,dict) else v
    shutil.copy(p,name+'_i2v.mp4');print(name,'ok',round(time.time()-t),'s')
except Exception as e: print(name,'ERR',round(time.time()-t),str(e)[:300])
