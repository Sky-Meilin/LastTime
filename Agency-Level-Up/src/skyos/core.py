from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3]
SPEC=json.loads((ROOT/'SkyOS'/'manifest.json').read_text())
def valid(root,name,folder=False):
    if not name or '..' in Path(name).parts or Path(name).is_absolute():return False
    p=root
    for part in Path(name).parts:
        p=p/part
        if p.is_symlink() or getattr(p,'is_junction',lambda:False)():return False
    return p.is_dir() if folder else p.is_file()
def catalog(root=ROOT):
    out=[]
    for base in ['docs','Agency-Level-Up/src/docs','Agency-Level-Up/docs','SkyOS-Chore/docs','Sicherheitsrichtlinien/docs']:
        if valid(root,base,True):
            for p in (root/base).rglob('*.md'):
                n=p.relative_to(root).as_posix()
                if all(x.lower() not in ('private_docs','private-docs','libs') and not x.startswith('.') for x in p.relative_to(root).parts) and valid(root,n):out.append(n)
    return sorted(out)
