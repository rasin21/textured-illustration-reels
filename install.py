"""Install official ColorFigures and the textured illustration Reels skill."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import venv

HERE=Path(__file__).resolve().parent
URL='https://april-zhu.com/colorfigures/colorfigures.tar.gz'
SHA256='3b8c946481c5d99e33c39b362dd0396e515a614935d892da31d70f4baeaf077b'

def inventory(folder):
    return {p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='runtime.json'}

def extract_official(archive,dest):
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA256:
        raise ValueError('Official archive differs from the reviewed package hash; review before updating the pin')
    total=0
    with tarfile.open(archive,'r:gz') as tar:
        for member in tar.getmembers():
            path=PurePosixPath(member.name)
            if path.is_absolute() or '..' in path.parts or '\\' in member.name or ':' in member.name or not path.parts or path.parts[0]!='colorfigures':
                raise ValueError('Unsafe archive member: '+member.name)
            if not (member.isdir() or member.isfile()):raise ValueError('Links/devices are not allowed')
            total+=member.size
            if total>20_000_000:raise ValueError('Archive unexpectedly large')
            target=dest.joinpath(*path.parts)
            if not target.resolve().is_relative_to(dest.resolve()):raise ValueError('Archive escapes target')
            if member.isdir():target.mkdir(parents=True,exist_ok=True)
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                with tar.extractfile(member) as src,target.open('wb') as out:shutil.copyfileobj(src,out)
    source=dest/'colorfigures'
    for file in ['SKILL.md','LICENSE','assets/core.js','scripts/build.py']:
        if not (source/file).is_file():raise ValueError('Missing upstream file: '+file)
    return source

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,action='append',help='Skill root; repeat for multiple destinations')
    p.add_argument('--dry-run',action='store_true');p.add_argument('--download',action='store_true')
    p.add_argument('--deps',action='store_true',help='Install render dependencies in an isolated package-local venv')
    args=p.parse_args()
    roots=args.root or [Path.home()/'.claude'/'skills',Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'skills']
    roots=list(dict.fromkeys(root.expanduser().resolve() for root in roots))
    report={'official_source':URL,'official_sha256':SHA256,'dry_run':args.dry_run,'installs':[]}
    with tempfile.TemporaryDirectory(prefix='colorfigures-install-') as tmp:
        temp=Path(tmp);archive=HERE/'colorfigures.tar.gz'
        if args.download:
            archive=temp/'colorfigures.tar.gz'
            with urllib.request.urlopen(URL,timeout=60) as src,archive.open('wb') as out:shutil.copyfileobj(src,out)
        if not archive.is_file():raise FileNotFoundError('Bundled archive missing; use --download or restore the complete package')
        upstream=extract_official(archive,temp)
        for root in roots:
            for source in [upstream,HERE/'textured-illustration-reels']:
                dest=root/source.name
                if dest.is_symlink():raise ValueError('Refusing to replace linked skill directory: '+str(dest))
                if dest.exists() and not dest.is_dir():raise ValueError('Destination is not a directory: '+str(dest))
                equal=dest.exists() and inventory(dest)==inventory(source)
                row={'name':source.name,'path':str(dest),'action':'already current' if equal else 'install'}
                if dest.exists() and not equal:
                    backup=root.parent/'skill-backups'/(source.name+'-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
                    row['backup']=str(backup)
                report['installs'].append(row)
                if not args.dry_run and not equal:
                    root.mkdir(parents=True,exist_ok=True)
                    runtime=(dest/'runtime.json').read_text(encoding='utf-8') if (dest/'runtime.json').is_file() else None
                    if 'backup' in row:
                        backup=Path(row['backup']);backup.parent.mkdir(parents=True,exist_ok=True);dest.rename(backup)
                    shutil.copytree(source,dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
                    if runtime:(dest/'runtime.json').write_text(runtime,encoding='utf-8')
        if args.deps and not args.dry_run:
            env=HERE/'.venv'
            if not (env/'pyvenv.cfg').is_file():venv.EnvBuilder(with_pip=True).create(env)
            interpreter=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
            subprocess.run([str(interpreter),'-m','pip','install','-r',str(HERE/'textured-illustration-reels'/'scripts'/'requirements.txt')],check=True)
            runtime=json.dumps({'python':str(interpreter),'bundle':str(HERE)},ensure_ascii=False,indent=2)
            for root in roots:(root/'textured-illustration-reels'/'runtime.json').write_text(runtime,encoding='utf-8')
            report['python']=str(interpreter)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
