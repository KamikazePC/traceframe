"""Compile cumulative HTML stages. Validate and render the evidence ledger."""
import argparse,json,re
from pathlib import Path
from html import escape as h
from urllib.parse import urlsplit

def require(ok,context):
    if not ok: raise ValueError(str(context))

def resolve(root,ref):
    name,sep,pointer=ref.partition('#')
    p=(root/name).resolve()
    require(p.is_relative_to(root) and p.is_file() and sep and pointer,ref)
    if p.suffix=='.json':
        value=json.loads(p.read_text())
        require(pointer.startswith('/'),ref)
        for key in pointer[1:].split('/'):
            key=key.replace('~1','/').replace('~0','~')
            value=value[int(key)] if isinstance(value,list) and key.isdecimal() else value[key]
        require(value is not None,ref)
    else:
        require(re.fullmatch('L[1-9][0-9]*',pointer) and int(pointer[1:])<=len(p.read_text().splitlines()),ref)
    return f'<a href="{h(name)}">{h(ref)}</a>'

def report(root,claims):
    require(claims,'Empty report')
    rows=[]
    for c in claims:
        kind=c['kind']
        require(kind in ('fact','inference','unknown','choice','comparison'),c)
        require(c['text'].strip() and c['sources'],c)
        links=[resolve(root,s) for s in c['sources']]
        if kind=='inference':
            require(c['confidence'] in ('low','medium','high') and c['why'].strip()
                    and isinstance(c['alternatives'],list) and any(x.strip() for x in c['alternatives']),c)
        if kind=='comparison': require(c['why'].strip(),c)
        if c.get('mechanism'): require(c.get('docs'),c)
        for doc in c.get('docs',[]):
            url=urlsplit(doc)
            require(url.scheme=='https' and url.hostname,doc)
            links.append(f'<a href="{h(doc)}">{h(url.hostname+url.path)}</a>')
        label=kind+' · '+({'fact':'verified','unknown':'unverified'}.get(kind,c.get('confidence','')))
        detail=c.get('why','')
        if c.get('alternatives'): detail+=' Alternatives include '+', '.join(c['alternatives'])+'.'
        rows.append(f'<article><b>{h(label.rstrip(" ·"))}</b><h3>{h(c["text"])}</h3>{h(detail)}<p>{" · ".join(links)}</p></article>')
    return ''.join(rows)

def build(root,draft):
    stages=json.loads((root/'stages.json').read_text())
    require(len(stages)>=2,'Include blank and final')
    css=body=js=''
    cards=[]
    for i,s in enumerate(stages):
        css+='\n'+s.get('css','')
        body=s.get('body',body)
        js+='\n'+s.get('js','')
        require(s['title'].strip() and s['note'].strip(),i)
        name=f'stage-{i:02}.html'
        title=h(s['title'])
        page=f'<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>\n<style>{css}\n</style>\n<body>{body}\n<script>{js}\n</script>'
        (root/name).write_text(page)
        cards.append(f'<button data-page="{name}"><b>{i:02}　{title}</b><br>{h(s["note"])}</button>')
    ledger='Draft · comparison pending' if draft else report(root,json.loads((root/'claims.json').read_text()))
    viewer="""<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Traceframe • Reconstruction</title>
<style>
*{box-sizing:border-box}body{max-width:1120px;margin:auto;padding:4vw;background:#f4f7f4;color:#112e2a;font:16px/1.45 system-ui}
header,main{display:flex;gap:20px;justify-content:space-between;align-items:center}nav{flex:1}section{flex:2;width:100%}
iframe{border:1px solid #b6cdc7;border-radius:16px;width:100%;height:410px;background:white}
button,article{display:block;border:0;border-top:1px solid #b6cdc7;padding:16px 8px;text-align:left;background:none;color:inherit;width:100%;font:inherit}
button{cursor:pointer;font-size:14px}button[aria-current=true]{background:#112e2a;color:#67f5cc;border-radius:10px;padding-left:16px}
a{color:#00685d;overflow-wrap:anywhere}p{font:13px/1.6 monospace}h3{margin:6px 0}article b{color:#00685d;text-transform:uppercase;letter-spacing:.1em;font-size:12px}
@media(max-width:700px){main{flex-direction:column}nav{width:100%}}
</style><header><h1>Traceframe</h1><a href="#report">Evidence ↓</a></header>
<main><nav>"""+''.join(cards)+"""</nav><section><iframe title="Stage" sandbox="allow-scripts"></iframe>
<a id="open" target="_blank" rel="noopener">Open stage ↗</a></section></main>
<h2 id="report">Evidence & comparison</h2>"""+ledger+"""
<script>
const steps=[...document.querySelectorAll('button')]
for(const step of steps)step.onclick=()=>{
 for(const b of steps)b.setAttribute('aria-current',b===step)
 document.querySelector('iframe').src=document.querySelector('#open').href=step.dataset.page
}
steps[0].click()
</script>"""
    (root/'index.html').write_text(viewer)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('project',type=Path)
    p.add_argument('--draft',action='store_true')
    args=p.parse_args()
    build(args.project.resolve(),args.draft)
