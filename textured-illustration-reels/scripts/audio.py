"""Original sample-free musical loop and config-aligned switch/chime effects."""
import json
from pathlib import Path
import subprocess
import wave
import numpy as np

def create_audio(cfg,out,ffmpeg,music_path=None,music_credit=None):
    out=Path(out);sr=48000;d=cfg['duration'];n=round(sr*d)
    rng=np.random.default_rng(20261021);music=np.zeros((n,2));effects=np.zeros((n,2))
    def place(track,start,signal,gain=1,pan=0):
        index=(np.arange(len(signal))+round(start*sr))%n
        # add.at also handles long note tails that wrap more than once.
        np.add.at(track[:,0],index,signal*gain*np.sqrt((1-pan)/2))
        np.add.at(track[:,1],index,signal*gain*np.sqrt((1+pan)/2))
    def piano(midi,seconds=4):
        t=np.arange(round(seconds*sr))/sr;hz=440*2**((midi-69)/12);sig=np.zeros_like(t)
        for k,amp in [(1,1),(2,.24),(3,.072),(4,.028),(6,.007)]:
            sig+=amp*np.sin(2*np.pi*hz*(k+.00009*k*k)*t)*np.exp(-t*(1.05+k*.24))
        return sig*np.minimum(t/.008,1)*(1-np.exp(-t*900))*np.minimum((seconds-t)/.18,1)
    source='Original synthesized piano-style composition; no third-party samples or downloaded music'
    if music_path:
        if not music_credit:raise ValueError('--music-credit is required for external music')
        decoded=out/'.render'/'external-music.wav'
        subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(music_path),'-t',str(d+1),'-ac','2','-ar',str(sr),'-c:a','pcm_s16le',str(decoded)],check=True)
        with wave.open(str(decoded),'rb') as f: raw=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)/32768.
        if len(raw)<sr:raise ValueError('External music must be at least one second')
        # Circular overlap avoids an abrupt cut when the input is shorter than the video.
        fade=min(round(.5*sr),len(raw)//4);period=len(raw)-fade
        loop=raw[:period].copy()
        blend=np.linspace(0,1,fade)[:,None]
        loop[:fade]=raw[period:period+fade]*(1-blend)+raw[:fade]*blend
        music=loop[np.arange(n)%period]
        # The video itself must also wrap smoothly when its duration is not a source period.
        k=round(.35*sr);w=np.linspace(0,1,k)[:,None]
        music[-k:]=music[-k:]*(1-w)+music[:k]*w
        # Bring the final segment to the first sample, avoiding a second loop jump.
        correction=music[0]-music[-1];music[-k:]+=w*correction
        peak=np.max(np.abs(music))
        if peak>0:music*=.14/peak
        source=music_credit
    else:
        chords=[[60,64,67,71],[59,62,64,67],[57,60,64,67],[57,60,64,65],[57,60,62,64],[55,59,62,64],[55,60,62,64],[55,57,59,62]]
        basses=[48,47,45,41,50,43,48,43];bar=d/8
        for b,(notes,bass) in enumerate(zip(chords,basses)):
            place(music,b*bar,piano(bass,5),.067,-.12)
            for beat,note in enumerate(notes):place(music,b*bar+beat*bar/4,piano(note),.087,(-.18,.12,-.05,.18)[beat])
            if b in (2,6):place(music,b*bar+3*bar/4,piano(notes[-1]+12,3),.026,.1)
        dry=music.copy()
        for delay,gain in [(.073,.14),(.149,.10),(.263,.075),(.431,.045),(.719,.025)]:music+=np.roll(dry,round(delay*sr),axis=0)*gain
    events=[]
    for start,on in [(cfg['lamp']['on'],True),(cfg['lamp']['off'],False)]:
        t=np.arange(round(.13*sr))/sr;raw=rng.normal(0,1,len(t));low=np.convolve(raw,np.ones(6)/6,mode='same')
        click=((raw-low)*np.exp(-t*125)*.16+np.sin(2*np.pi*(1050 if on else 740)*t)*np.exp(-t*85)*.085+np.sin(2*np.pi*180*t)*np.exp(-t*45)*.025)*np.minimum(t/.0007,1)
        place(effects,start,click,1,.18);events.append({'time':start,'event':'lamp on' if on else 'lamp off','effect':'switch click'})
    for start,_ in cfg['hearts']['events']:
        for offset,hz,gain in [(0,1318.51,.095),(.095,1975.53,.065)]:
            t=np.arange(round(.95*sr))/sr;s=(np.sin(2*np.pi*hz*t)+.18*np.sin(2*np.pi*2.005*hz*t))*np.exp(-t*6.5)*np.minimum(t/.008,1)*np.minimum((.95-t)/.12,1)
            place(effects,start+offset,s,gain,-.1 if offset==0 else .1)
        events.append({'time':start,'event':'heart','effect':'soft chime'})
    mix=np.tanh((music+effects)*1.5)*.9*1.4
    peak=float(np.max(np.abs(mix)))
    if peak>.9:mix*=.9/peak
    def save(name,data):
        with wave.open(str(out/name),'wb') as f:
            f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(data,-1,1)*32767).astype('<i2').tobytes())
    save('music.wav',music);save('effects.wav',effects);save('mix.wav',mix)
    report={'duration_seconds':d,'sample_rate':sr,'channels':2,'music_source':source,'events':events,
            'peak_dbfs':float(20*np.log10(max(np.max(np.abs(mix)),1e-12))),
            'rms_dbfs':float(20*np.log10(max(np.sqrt(np.mean(mix**2)),1e-12))),
            'seam_sample_difference':float(np.max(np.abs(mix[-1]-mix[0])))}
    (out/'audio-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if report['seam_sample_difference']>.03:raise ValueError('Audio boundary jump exceeds .03 amplitude')
    return report
