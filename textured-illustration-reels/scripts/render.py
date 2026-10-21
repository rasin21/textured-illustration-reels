"""Capture the shared canvas using gstack /browse, then encode and fully decode MP4."""
import argparse
import hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import threading
import time
from urllib.parse import urlsplit
from PIL import Image
from build import validate
from audio import create_audio

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True);p.add_argument('--browse',required=True)
    p.add_argument('--ffmpeg');p.add_argument('--music',type=Path);p.add_argument('--music-credit')
    p.add_argument('--reuse-frames',action='store_true');p.add_argument('--chunk',type=int,default=60)
    args=p.parse_args();root=args.project.resolve();cfg=json.loads((root/'config.json').read_text(encoding='utf-8'));validate(cfg)
    work=root/'.render';frames=work/'frames';frames.mkdir(parents=True,exist_ok=True)
    count=round(cfg['duration']*cfg['fps']);token=secrets.token_urlsafe(24)
    if not 1<=args.chunk<=120:raise ValueError('--chunk must be 1–120')
    ffmpeg=args.ffmpeg or shutil.which('ffmpeg')
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    fingerprint=hashlib.sha256(b''.join((root/name).read_bytes() for name in ['config.json','scene.png','illustration.html'])).hexdigest()
    progress={'completed':0,'error':None,'validation':None}
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
        def log_message(self,*a):pass
        def do_POST(self):
            if self.headers.get('X-Render-Token')!=token:self.send_error(403);return
            try: size=int(self.headers.get('Content-Length','0'))
            except ValueError:self.send_error(400);return
            if not 0<size<16_000_000:self.send_error(400);return
            path=urlsplit(self.path).path;data=self.rfile.read(size)
            if path.startswith('/__frame/'):
                num=path.rsplit('/',1)[-1]
                if not num.isdecimal() or not 0<=int(num)<count:self.send_error(400);return
                (frames/f'{int(num):04d}.jpg').write_bytes(data)
            elif path=='/__poster':(root/'illustration.png').write_bytes(data)
            elif path=='/__validation':progress['validation']=json.loads(data)
            elif path=='/__progress':progress.update(json.loads(data))
            elif path=='/__error':progress['error']=data.decode('utf-8',errors='replace')
            else:self.send_error(404);return
            self.send_response(200);self.end_headers();self.wfile.write(b'OK')
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url=f'http://127.0.0.1:{server.server_port}/illustration.html?capture=1&token={token}'
    def browse(*a):
        r=subprocess.run([args.browse,*map(str,a)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=45)
        if r.returncode:raise RuntimeError('gstack '+str(a[0])+': '+r.stderr[-1500:]+r.stdout[-1500:])
        return r.stdout
    def dispatch(js):
        path=work/'dispatch.js';path.write_text(js,encoding='utf-8');browse('eval',path)
    def open_ready(restart=False):
        if restart:browse('stop')
        browse('goto',url)
        deadline=time.monotonic()+25
        while 'true' not in browse('js','Boolean(window.textureReels && window.textureReels.ready)'):
            if time.monotonic()>deadline:raise TimeoutError('HTML did not become ready')
            time.sleep(.5)
    def wait_for(test,limit,label):
        deadline=time.monotonic()+limit
        while not test():
            if progress['error']:raise RuntimeError(progress['error'])
            if time.monotonic()>deadline:raise TimeoutError(label)
            time.sleep(.3)
    try:
        open_ready()
        dispatch('window.textureReels.check().catch(e=>fetch("/__error",{method:"POST",headers:{"X-Render-Token":new URLSearchParams(location.search).get("token")},body:e.stack}));')
        wait_for(lambda:progress['validation'] is not None,30,'Canvas validation timed out')
        val=progress['validation']
        if not val['seamless_visual'] or not all(val['effect_pixel_changes'].values()):raise ValueError('Visual loop/effect check failed')
        manifest=work/'frames-manifest.json'
        reuse=args.reuse_frames and manifest.exists() and json.loads(manifest.read_text())=={'fingerprint':fingerprint,'frames':count}
        reuse=reuse and all((frames/f'{i:04d}.jpg').is_file() for i in range(count))
        if not reuse:
            for start in range(0,count,args.chunk):
                end=min(start+args.chunk,count)
                # Long canvas exports accumulate Chromium memory. Recycle only the
                # dedicated gstack renderer between bounded groups of frames.
                if start and start%(args.chunk*2)==0:open_ready(restart=True)
                for attempt in range(2):
                    progress['error']=None
                    try:
                        dispatch(f'window.textureReels.renderBatch({start},{end}).catch(()=>{{}});')
                        wait_for(lambda:progress['completed']>=end,150,f'Frame batch {start}–{end} timed out')
                        break
                    except (RuntimeError,TimeoutError,subprocess.TimeoutExpired):
                        if attempt:raise
                        print(f'Restarting renderer for batch {start}–{end}',flush=True)
                        open_ready(restart=True)
                print(f'frames {end}/{count}',flush=True)
            manifest.write_text(json.dumps({'fingerprint':fingerprint,'frames':count}),encoding='utf-8')
        with Image.open(root/'illustration.png') as im:
            if im.size!=(cfg['width'],cfg['height']):raise ValueError('PNG dimensions incorrect')
        audio=create_audio(cfg,root,ffmpeg,args.music,args.music_credit)
        video=root/'reels.mp4'
        subprocess.run([ffmpeg,'-hide_banner','-loglevel','warning','-y','-framerate',str(cfg['fps']),'-i',str(frames/'%04d.jpg'),'-i',str(root/'mix.wav'),'-t',str(cfg['duration']),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-threads','4','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title='+cfg['title'],str(video)],check=True)
        decoded=subprocess.run([ffmpeg,'-hide_banner','-i',str(video),'-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace')
        (work/'decode-validation.txt').write_text(decoded.stderr,encoding='utf-8')
        if decoded.returncode or f'{cfg["width"]}x{cfg["height"]}' not in decoded.stderr:raise RuntimeError('MP4 full decode/dimensions failed')
        decoded_counts=re.findall(r'frame=\s*(\d+)',decoded.stderr)
        if not decoded_counts or int(decoded_counts[-1])!=count:raise RuntimeError('Decoded MP4 frame count differs from requested count')
        val.update({'full_decode':True,'decoded_frames':int(decoded_counts[-1]),'source_fingerprint':fingerprint,'frames':count,'codec':'H.264 / yuv420p + AAC','png_size':[cfg['width'],cfg['height']],'audio_peak_dbfs':audio['peak_dbfs'],'audio_seam_difference':audio['seam_sample_difference'],'mp4_bytes':video.stat().st_size})
        (root/'validation.json').write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'html':str(root/'illustration.html'),'png':str(root/'illustration.png'),'mp4':str(video),'validation':val},ensure_ascii=False),flush=True)
    finally:server.shutdown();server.server_close()

if __name__=='__main__':main()
