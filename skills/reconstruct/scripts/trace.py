"""Traceframe evidence capture and comparison. Run with --help."""
import argparse, json, hashlib, subprocess, shutil
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image, ImageChops, ImageStat

def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf8')

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def analyze(paths, out):
    items, prev = [], None
    for path in paths:
        with Image.open(path) as src:
            im = src.convert('RGBA')
            rec = dict(file=path.name, sha256=digest(path), size=im.size,
                       software=str(src.info.get('Software') or src.getexif().get(305) or '')[:200],
                       format=src.format, frames=getattr(src,'n_frames',1))
        hist = im.getcolors(65536)
        rec['top_RGBA_counts'] = sorted(hist,reverse=True)[:8] if hist else None
        if prev and prev.size == im.size:
            rec['change_from_previous_xyxy'] = ImageChops.difference(prev,im).getbbox(alpha_only=False)
        items.append(rec)
        prev = im
    save(out/'pixels.json',items)

def video(path,out,limit):
    meta=json.loads(subprocess.check_output([
        'ffprobe','-v','error','-select_streams','v:0','-read_intervals',f'%+#{limit+32}',
        '-show_entries','stream=codec_name,width,height,avg_frame_rate,duration:frame=best_effort_timestamp_time',
        '-of','json',str(path.resolve())]))
    subprocess.run(['ffmpeg','-v','error','-i',str(path.resolve()),'-map','0:v:0',
                    '-frames:v',str(limit),'-fps_mode','passthrough',str(out/'f%06d.png')],check=True)
    files=sorted(out.glob('f*.png'))
    if not files: raise ValueError('No decoded frames')
    meta.update(sha256=digest(path),decoded=len(files),limit=limit)
    save(out/'video.json',meta)
    analyze(files,out)

def compare(a,b,out):
    x,y=[Image.open(p).convert('RGBA') for p in (a,b)]
    if x.size!=y.size: raise ValueError('Different sizes. Align capture settings first.')
    diff=ImageChops.difference(x,y)
    mask=diff.getchannel(0)
    for i in range(1,4): mask=ImageChops.lighter(mask,diff.getchannel(i))
    mask.save(out/'max-channel.png')
    save(out/'diff.json',dict(inputs=[digest(a),digest(b)],size=x.size,
        changed=x.width*x.height-mask.histogram()[0],bbox=mask.getbbox(),mean_absolute_RGBA=ImageStat.Stat(diff).mean))

SNAP="""selector => {
 const all=[...document.querySelectorAll(selector)]
 const nodes=all.slice(0,250).map(e=>{
   const r=e.getBoundingClientRect(), s=getComputedStyle(e)
   const props='display position gridTemplateColumns flexDirection justifyContent alignItems gap margin padding boxSizing backgroundColor color border borderRadius boxShadow fontFamily fontSize fontWeight lineHeight letterSpacing opacity transform transition animation overflow touchAction scrollSnapType'.split(' ')
   return {tag:e.localName,id:e.id,classes:e.getAttribute('class'),parent:all.indexOf(e.parentElement),
     rect:[r.x,r.y,r.width,r.height],checked:e.checked,expanded:e.getAttribute('aria-expanded'),
     styles:Object.fromEntries(props.map(k=>[k,s[k]]))}
 })
 return {viewport:[innerWidth,innerHeight,devicePixelRatio],scroll:[scrollX,scrollY],
  matches:all.length,nodes,animations:document.getAnimations().slice(0,100).map(a=>({
    type:a.constructor.name,property:a.transitionProperty,name:a.animationName,
    target:all.indexOf(a.effect?.target),time:a.currentTime,timing:a.effect?.getTiming(),
    frames:a.effect?.getKeyframes().slice(0,30)}))}
}"""

def web(args,out):
    from playwright.sync_api import sync_playwright
    url=args.source
    if urlsplit(url).scheme not in ('http','https'): url=Path(url).resolve(strict=True).as_uri()
    actions=json.loads(args.actions.read_text()) if args.actions else []
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which('chromium'))
        page=browser.new_page(viewport=dict(width=args.width,height=args.height))
        page.set_default_timeout(8000)
        resources=[]
        def log(response):
            u=urlsplit(response.url)
            if u.scheme in ('http','https'):
                resources.append([response.status,response.request.resource_type,u.hostname,u.path])
        page.on('response',log)
        page.goto(url,wait_until='domcontentloaded')
        page.evaluate('document.fonts.ready.then(()=>true)')
        for i,act in enumerate([['wait',args.wait]]+actions):
            op,*values=act
            if op=='wait': page.wait_for_timeout(*values)
            elif op=='wheel': page.mouse.wheel(*values)
            elif op=='drag': page.drag_and_drop(*values)
            elif op in ('click','focus','hover','press'): getattr(page.locator(values[0]),op)(*values[1:])
            elif op!='sample': raise ValueError(op)
            state=page.evaluate(SNAP,args.selector)
            state.update(action=act, browser=browser.version,resources=list(resources))
            save(out/f'{i}.json',state)
            if op!='sample': page.screenshot(path=out/f'{i}.png')
        browser.close()

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    sub=cli.add_subparsers(dest='mode',required=True)
    for mode in ['images','video','web','diff']:
        p=sub.add_parser(mode)
        p.add_argument('output',type=Path)
        if mode=='web':
            p.add_argument('source')
            p.add_argument('--actions',type=Path)
            p.add_argument('--selector',default='body,body *')
            for name,v in [('width',1280),('height',800),('wait',300)]:
                p.add_argument('--'+name,type=int,default=v)
        else:
            p.add_argument('paths',type=Path,nargs={'images':'+','video':1,'diff':2}[mode])
            if mode=='video': p.add_argument('--limit',type=int,default=120)
    a=cli.parse_args()
    a.output.mkdir(parents=True)
    if a.mode=='web': web(a,a.output)
    elif a.mode=='images': analyze(a.paths,a.output)
    elif a.mode=='diff': compare(*a.paths,a.output)
    else: video(a.paths[0],a.output,a.limit)
