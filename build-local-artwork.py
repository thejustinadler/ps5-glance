"""Build a Glance overlay directory from exact approved frames or local source pairs.

No downloads. Supply images you are permitted to use and keep the output private
unless you have permission to redistribute it.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import shutil
from PIL import Image

ROOT=Path(__file__).resolve().parent
IMG_TYPES=('.png','.jpg','.jpeg','.webp')
Image.MAX_IMAGE_PIXELS=25_000_000

def input_files(path, extensions):
    return [p for ext in extensions if (p:=path.with_suffix(ext)).is_file() and not p.is_symlink()]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,default=ROOT/'banners'/'manifest.json')
    p.add_argument('--renderer',type=Path,default=ROOT/'render-cinematic.py')
    p.add_argument('--inputs',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--require-all',action='store_true')
    a=p.parse_args()
    if a.output.exists():
        p.error('Choose a fresh output directory; existing overlays are never overwritten.')
    games=json.loads(a.catalog.read_text())['games']
    spec=importlib.util.spec_from_file_location('glance_cinematic_renderer',a.renderer)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    missing=[]
    result=[]
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        folder=Path(tmp)/'overlay'
        folder.mkdir()
        for g in games:
            file=Path(g['file'])
            if file.name!=g['file'] or file.suffix!='.png':
                raise ValueError('Invalid catalog filename')
            name=file.stem
            approved=a.inputs/name/'approved.png'
            target=folder/file
            if approved.is_symlink(): raise ValueError(f'Unexpected symlink: {name}')
            if approved.is_file():
                with Image.open(approved,formats=['PNG']) as frame:
                    if frame.size!=(192,32) or frame.is_animated:
                        raise ValueError(f'Expected a still 192×32 PNG: {name}')
                    frame.convert('RGB').save(target,optimize=True)
            else:
                home=a.inputs/name
                logo=home/'logo.png'
                art=input_files(home/'art',IMG_TYPES)
                if len(art)>1: raise ValueError(f'Multiple artwork files: {name}')
                if not art or not logo.is_file() or logo.is_symlink():
                    missing.append(g['title']); continue
                settings=home/'crop.json'
                opts=json.loads(settings.read_text()) if settings.is_file() and not settings.is_symlink() else {}
                x,y=opts.get('x',.55),opts.get('y',.42)
                dark=opts.get('dark_logo',False)
                if not (0<=x<=1 and 0<=y<=1) or not isinstance(dark,bool):
                    raise ValueError(f'Invalid crop settings: {name}')
                with Image.open(art[0],formats=['JPEG','PNG','WEBP']) as scene:
                    with Image.open(logo,formats=['PNG']) as mark:
                        m.render(scene,mark,(x,y),dark).save(target,optimize=True)
            result.append(g)
        if a.require_all and missing:
            p.error(f'{len(missing)} titles need an approved frame or both source images. Nothing written.')
        if not result:
            p.error('No valid artwork pairs or approved frames. Nothing written.')
        (folder/'manifest.json').write_text(json.dumps({'games':result},ensure_ascii=False,indent=2)+'\n')
        (folder/'missing-titles.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2)+'\n')
        shutil.move(str(folder),str(a.output))
    print(f'{len(result)} local overlays; {len(missing)} awaiting source images.')

if __name__=='__main__':
    main()
