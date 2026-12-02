import json, os, csv, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read_json(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def write_json(path,data):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True); t=p.with_suffix(p.suffix+'.tmp'); t.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8'); os.replace(t,p)
def clip(v,lo,hi): return max(lo,min(hi,v))
def wrap(a): return math.atan2(math.sin(a),math.cos(a))
def csv_open(path, fields):
    f=open(path,'w',newline='',encoding='utf-8'); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); return f,w
