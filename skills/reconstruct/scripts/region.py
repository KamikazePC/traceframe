"""Measure an explicitly selected colour within a fixed crop over ordered frames."""
from PIL import Image,ImageColor
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('box',help='left,top,right,bottom (exclusive right and bottom)')
p.add_argument('color',help='HTML colour')
p.add_argument('files',nargs='+',type=Path)
p.add_argument('--tolerance',type=int,default=0)
a=p.parse_args()
l,t,r,b=map(int,a.box.split(','))
target=ImageColor.getrgb(a.color)
rows=[]
for f in a.files:
    with Image.open(f) as im:
        if not (0<=l<r<=im.width and 0<=t<b<=im.height): raise ValueError('Invalid region')
        crop=im.crop((l,t,r,b)).convert('RGBA')
    hits=0
    x0,y0,x1,y1,sx,sy=r,b,l,t,0,0
    for i,(red,green,blue,alpha) in enumerate(crop.get_flattened_data()):
        if alpha!=255 or max(abs(u-v) for u,v in zip((red,green,blue),target))>a.tolerance: continue
        x,y=l+i%crop.width,t+i//crop.width
        hits+=1
        sx+=x
        sy+=y
        x0,y0,x1,y1=min(x,x0),min(y,y0),max(x+1,x1),max(y+1,y1)
    rows.append(dict(file=f.name,count=hits,bounds=[x0,y0,x1,y1] if hits else None,
                     center=[sx/hits,sy/hits] if hits else None))
print(json.dumps(dict(box=a.box,rgb=target,tolerance=a.tolerance,frames=rows),indent=2))
