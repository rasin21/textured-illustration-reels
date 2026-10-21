"""Build one portable ColorFigures HTML from a clean 9:16 plate and config."""
import argparse
import base64
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]

def validate(c):
    for key in ('width', 'height', 'fps'):
        if not isinstance(c[key], int) or not 1 <= c[key] <= 4096:
            raise ValueError(f'Invalid {key}')
    if c['width'] % 2 or c['height'] % 2 or abs(c['width']/c['height'] - 9/16) > .001:
        raise ValueError('Use even-sized 9:16 output')
    d = c['duration']
    if not isinstance(d, (int, float)) or not math.isfinite(d) or not 15 <= d <= 180:
        raise ValueError('duration must be 15–180 seconds')
    if abs(d*c['fps']-round(d*c['fps'])) > 1e-6:
        raise ValueError('duration*fps must be integral')
    lamp=c['lamp']
    if not 0 < lamp['fade'] < lamp['on'] < lamp['off'] < d-lamp['fade']:
        raise ValueError('Lamp must finish turning off before the loop ends')
    period=c['steam']['period']
    if period <= 0 or abs(d/period-round(d/period)) > 1e-6:
        raise ValueError('Steam needs an integer number of periods per loop')
    if not 0 <= c['poster_time'] < d:
        raise ValueError('poster_time out of range')
    for start,length in c['hearts']['events']:
        if not 0 < start < start+length < d or length <= 1.8:
            raise ValueError('Hearts must fade out before the end')
    def point(p):
        if len(p) != 2 or not all(isinstance(v,(float,int)) and math.isfinite(v) for v in p):
            raise ValueError('Invalid coordinate')
        if not 0 <= p[0] <= c['width'] or not 0 <= p[1] <= c['height']:
            raise ValueError('Anchor outside canvas')
    if len(lamp['beam']) != 4: raise ValueError('Lamp beam needs 4 corners')
    for p in lamp['beam']: point(p)
    point(lamp['pool'][:2]); point(c['steam']['origin'])
    if len(lamp['pool'])!=4 or min(lamp['pool'][2:])<=0: raise ValueError('Invalid light pool')
    if min(c['steam']['height'],c['steam']['width'])<=0: raise ValueError('Invalid steam size')
    for x,y,size in c['hearts']['anchors']:
        point([x,y])
        if size<=0: raise ValueError('Invalid heart size')
    if not c['quote'] or not all(isinstance(x,str) for x in c['quote']):
        raise ValueError('quote must contain text lines')

def find_colorfigures(explicit=None):
    candidates=[Path(explicit)] if explicit else []
    candidates += [Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'skills'/'colorfigures',
                   Path.home()/'.claude'/'skills'/'colorfigures',SKILL.parent/'colorfigures']
    for p in candidates:
        if (p/'assets'/'core.js').is_file() and (p/'scripts'/'build.py').is_file(): return p
    raise FileNotFoundError('ColorFigures not installed; run the bundle install.py first')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True);p.add_argument('--scene',type=Path,required=True)
    p.add_argument('--config',type=Path,required=True);p.add_argument('--colorfigures',type=Path)
    args=p.parse_args();out=args.project.resolve();out.mkdir(parents=True,exist_ok=True)
    cfg=json.loads(args.config.read_text(encoding='utf-8-sig'));validate(cfg)
    with Image.open(args.scene) as image:
        if abs(image.width/image.height-9/16)>.01:
            raise ValueError('Source plate is not 9:16; generate an edge-to-edge portrait plate first')
        image.convert('RGB').save(out/'scene.png')
    (out/'config.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
    cf=find_colorfigures(args.colorfigures)
    text=(SKILL/'assets'/'figure.template.html').read_text(encoding='utf-8')
    embedded=json.dumps(cfg,ensure_ascii=False).replace('<','\\u003c')
    image_uri='data:image/png;base64,'+base64.b64encode((out/'scene.png').read_bytes()).decode('ascii')
    text=text.replace('__CONFIG__',embedded).replace('__IMAGE__',json.dumps(image_uri))
    (out/'figure.html').write_text(text,encoding='utf-8')
    shutil.copy2(cf/'assets'/'core.js',out/'core.js')
    subprocess.run([sys.executable,str(cf/'scripts'/'build.py'),str(out/'figure.html'),str(out/'illustration.html')],check=True)
    # Preserve MIT attribution in the derivative standalone file, not just the skill installation.
    license_text=(cf/'LICENSE').read_text(encoding='utf-8')
    html=(out/'illustration.html').read_text(encoding='utf-8')
    html=html.replace('<head>','<head><!-- ColorFigures license\n'+license_text.replace('--','—')+'\n--> ',1)
    (out/'illustration.html').write_text(html,encoding='utf-8')
    print(json.dumps({'html':str(out/'illustration.html'),'colorfigures':str(cf),'width':cfg['width'],'height':cfg['height']},ensure_ascii=False))

if __name__=='__main__':main()
