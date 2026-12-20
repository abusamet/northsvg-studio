# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""NorthSVG Studio core: unified SVG generation for image, motion, text, audio."""
from __future__ import annotations
import json, math, os, re, html
from dataclasses import dataclass, field, asdict
from typing import Any
import xml.etree.ElementTree as ET

NAVY="#0A1F44"; GOLD="#C9A227"; VERSION="0.1.0"
COLORS={"navy":NAVY,"gold":GOLD,"red":"#E63946","green":"#2A9D8F","blue":"#2563EB","yellow":"#F4D35E","orange":"#F77F00","purple":"#7B2CBF","pink":"#EF476F","white":"#FFFFFF","black":"#111111","cyan":"#00B4D8","teal":"#008080","gray":"#6B7280","grey":"#6B7280",
# Bangla
"লাল":"#E63946","সবুজ":"#2A9D8F","নীল":"#2563EB","হলুদ":"#F4D35E","কমলা":"#F77F00","সোনালি":GOLD,"সাদা":"#FFFFFF","কালো":"#111111","গোলাপি":"#EF476F","বেগুনি":"#7B2CBF"}
SHAPES={"circle":"circle","বৃত্ত":"circle","square":"rect","বর্গ":"rect","rectangle":"rect","আয়তক্ষেত্র":"rect","triangle":"polygon","ত্রিভুজ":"polygon","star":"polygon","তারা":"polygon","heart":"path","হৃদয়":"path","line":"line","রেখা":"line","sun":"circle","সূর্য":"circle","moon":"circle","চাঁদ":"circle","house":"polygon","বাড়ি":"polygon","tree":"polygon","গাছ":"polygon","mountain":"polygon","পাহাড়":"polygon","river":"path","নদী":"path","boat":"polygon","নৌকা":"polygon","compass":"polygon","কম্পাস":"polygon"}
POSITIONS={"left":(0.22,0.5),"বামে":(0.22,0.5),"right":(0.78,0.5),"ডানে":(0.78,0.5),"center":(0.5,0.5),"মাঝে":(0.5,0.5),"top":(0.5,0.22),"উপরে":(0.5,0.22),"bottom":(0.5,0.78),"নিচে":(0.5,0.78),"top-left":(0.22,0.22),"top-right":(0.78,0.22),"bottom-left":(0.22,0.78),"bottom-right":(0.78,0.78)}
SIZES={"small":40,"ছোট":40,"medium":80,"মাঝারি":80,"large":140,"বড়":140,"huge":200,"বিশাল":200}
ANIMATIONS={"move","fade","scale","rotate","pulse","float","spin","নড়াচড়া","ঘূর্ণন"}

def esc(s:Any)->str: return html.escape(str(s),quote=True)
def clamp(v,a,b): return max(a,min(b,v))

@dataclass
class Element:
    kind:str="circle"; x:float=400; y:float=300; size:float=80; fill:str=GOLD; stroke:str=NAVY; opacity:float=1.0; text:str=""; animation:str=""; duration:float=3.0; label:str=""
    def to_dict(self): return asdict(self)

@dataclass
class Scene:
    title:str="NorthSVG Scene"; width:int=800; height:int=600; background:str=NAVY; elements:list=field(default_factory=list); text:str=""; audio:list=field(default_factory=list); metadata:dict=field(default_factory=dict)
    def to_dict(self): return {"title":self.title,"width":self.width,"height":self.height,"background":self.background,"elements":[e.to_dict() if isinstance(e,Element) else e for e in self.elements],"text":self.text,"audio":self.audio,"metadata":self.metadata}

def parse_prompt(prompt:str,width=800,height=600)->Scene:
    if not prompt or not prompt.strip(): raise ValueError("prompt required")
    low=prompt.lower(); scene=Scene(title=prompt.strip()[:80],width=width,height=height)
    # background
    for name,col in COLORS.items():
        if f"{name} background" in low or f"background {name}" in low: scene.background=col
    # quoted text
    m=re.search(r'"([^"]+)"|“([^”]+)”',prompt)
    if m: scene.text=m.group(1) or m.group(2)
    # split clauses
    clauses=re.split(r'\band\b|,|;|এবং|আর',low)
    found=False
    for clause in clauses:
        shape=None; label=""
        for word,kind in SHAPES.items():
            if word in clause: shape=kind; label=word; break
        if not shape: continue
        found=True
        fill=GOLD
        for name,col in COLORS.items():
            if name in clause: fill=col; break
        x,y=width/2,height/2
        for name,(fx,fy) in POSITIONS.items():
            if name in clause: x,y=width*fx,height*fy; break
        size=80
        for name,s in SIZES.items():
            if name in clause: size=s; break
        anim=""
        for a in ANIMATIONS:
            if a in clause: anim={"নড়াচড়া":"move","ঘূর্ণন":"rotate","spin":"rotate","float":"move","pulse":"scale"}.get(a,a); break
        scene.elements.append(Element(kind=shape,x=x,y=y,size=size,fill=fill,animation=anim,label=label))
    if not found:
        scene.elements.append(Element(kind="polygon",x=width/2,y=height/2,size=140,fill=GOLD,label="compass",animation="rotate"))
        if not scene.text: scene.text=prompt.strip()[:60]
    # audio hint
    if any(w in low for w in ["music","audio","song","tone","গান","সুর"]):
        scene.audio=tone_sequence("pentatonic")
    if any(w in low for w in ["animate","animation","video","moving","অ্যানিমেশন"]):
        for e in scene.elements:
            if not e.animation: e.animation="float" if False else "move"
    return scene

def scene_from_dict(data:dict)->Scene:
    if not isinstance(data,dict): raise ValueError("scene must be object")
    els=[]
    for e in data.get("elements",[]):
        if isinstance(e,Element): els.append(e)
        elif isinstance(e,dict):
            allowed={k:v for k,v in e.items() if k in Element.__dataclass_fields__}
            els.append(Element(**allowed))
        else: raise ValueError("element must be object")
    return Scene(title=str(data.get("title","NorthSVG Scene")),width=int(data.get("width",800)),height=int(data.get("height",600)),background=str(data.get("background",NAVY)),elements=els,text=str(data.get("text","")),audio=list(data.get("audio",[])),metadata=dict(data.get("metadata",{})))

def validate_scene(scene:Scene)->list[str]:
    errs=[]
    if scene.width<=0 or scene.height<=0: errs.append("canvas size must be positive")
    if scene.width>10000 or scene.height>10000: errs.append("canvas too large")
    for i,e in enumerate(scene.elements):
        if e.size<=0: errs.append(f"element {i} size must be positive")
        if not (0<=e.opacity<=1): errs.append(f"element {i} opacity out of range")
        if e.animation and e.animation not in {"move","fade","scale","rotate"}: errs.append(f"element {i} unknown animation {e.animation}")
    return errs

def _points(cx,cy,r,n,rot=-90):
    return " ".join(f"{cx+r*math.cos(math.radians(rot+360*i/n)):.1f},{cy+r*math.sin(math.radians(rot+360*i/n)):.1f}" for i in range(n))
def _star(cx,cy,r):
    pts=[]
    for i in range(10):
        rad=r if i%2==0 else r*0.45; a=math.radians(-90+36*i); pts.append(f"{cx+rad*math.cos(a):.1f},{cy+rad*math.sin(a):.1f}")
    return " ".join(pts)

def _animation(e:Element)->str:
    if not e.animation: return ""
    d=e.duration
    if e.animation=="move": return f'<animateTransform attributeName="transform" type="translate" values="0 0;40 -20;0 0" dur="{d}s" repeatCount="indefinite"/>'
    if e.animation=="fade": return f'<animate attributeName="opacity" values="1;0.25;1" dur="{d}s" repeatCount="indefinite"/>'
    if e.animation=="scale": return f'<animateTransform attributeName="transform" type="scale" values="1;1.18;1" dur="{d}s" repeatCount="indefinite" additive="sum"/>'
    if e.animation=="rotate": return f'<animateTransform attributeName="transform" type="rotate" from="0 {e.x} {e.y}" to="360 {e.x} {e.y}" dur="{d*2}s" repeatCount="indefinite"/>'
    return ""

def _element_svg(e:Element)->str:
    anim=_animation(e); common=f'fill="{esc(e.fill)}" stroke="{esc(e.stroke)}" stroke-width="3" opacity="{e.opacity}"'
    label=f"<title>{esc(e.label or e.kind)}</title>" if e.label else ""
    if e.kind=="circle": body=f'<circle cx="{e.x}" cy="{e.y}" r="{e.size/2}" {common}>{label}{anim}</circle>'
    elif e.kind=="rect": body=f'<rect x="{e.x-e.size/2}" y="{e.y-e.size/2}" width="{e.size}" height="{e.size*0.75}" rx="12" {common}>{label}{anim}</rect>'
    elif e.kind=="line": body=f'<line x1="{e.x-e.size/2}" y1="{e.y}" x2="{e.x+e.size/2}" y2="{e.y}" stroke="{esc(e.fill)}" stroke-width="6" stroke-linecap="round">{label}{anim}</line>'
    elif e.kind=="path":
        s=e.size; d=f"M {e.x} {e.y+s*0.35} C {e.x-s*0.6} {e.y-s*0.1}, {e.x-s*0.25} {e.y-s*0.55}, {e.x} {e.y-s*0.15} C {e.x+s*0.25} {e.y-s*0.55}, {e.x+s*0.6} {e.y-s*0.1}, {e.x} {e.y+s*0.35} Z"
        body=f'<path d="{d}" {common}>{label}{anim}</path>'
    else:
        pts=_star(e.x,e.y,e.size/2) if e.label in {"star","তারা","compass","কম্পাস"} else _points(e.x,e.y,e.size/2,3 if e.label in {"triangle","ত্রিভুজ","mountain","পাহাড়","tree","গাছ"} else 5)
        body=f'<polygon points="{pts}" {common}>{label}{anim}</polygon>'
    if e.text:
        body+=f'<text x="{e.x}" y="{e.y+e.size/2+28}" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-size="24" fill="#FFFFFF">{esc(e.text)}</text>'
    return body

def tone_sequence(scale="pentatonic",base=261.63)->list[dict]:
    scales={"pentatonic":[0,2,4,7,9,12],"major":[0,2,4,5,7,9,11,12],"minor":[0,2,3,5,7,8,10,12]}
    if scale not in scales: raise ValueError(f"unknown scale {scale}")
    return [{"frequency":round(base*(2**(n/12)),2),"duration":0.35,"start":round(i*0.35,2)} for i,n in enumerate(scales[scale])]

def waveform_svg(samples=None,width=800,height=160)->str:
    if samples is None: samples=[math.sin(i/6)*math.exp(-i/90) for i in range(120)]
    if not samples: raise ValueError("samples required")
    mx=max(abs(s) for s in samples) or 1; mid=height/2
    pts=" ".join(f"{i*(width-20)/max(1,len(samples)-1)+10:.1f},{mid-(s/mx)*(mid-10):.1f}" for i,s in enumerate(samples))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="{NAVY}"/><polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-width="3"/></svg>'

def spectrogram_svg(frames=24,bins=16,width=800,height=240)->str:
    cells=[]
    cw=width/frames; ch=height/bins
    for f in range(frames):
        for b in range(bins):
            v=abs(math.sin(f/3+b/2))*abs(math.cos(b/4))
            cells.append(f'<rect x="{f*cw:.1f}" y="{height-(b+1)*ch:.1f}" width="{cw-1:.1f}" height="{ch-1:.1f}" fill="{GOLD}" opacity="{v:.2f}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="{NAVY}"/>{"".join(cells)}</svg>'

def generate_svg(scene:Scene,include_manifest=True)->str:
    errs=validate_scene(scene)
    if errs: raise ValueError("; ".join(errs))
    manifest={"generator":"NorthSVG Studio","version":VERSION,"scene":scene.to_dict(),"audio_tones":scene.audio,"modalities":["image","text"]+(["animation"] if any(e.animation for e in scene.elements) else [])+(["audio"] if scene.audio else [])}
    meta=f"<metadata>{esc(json.dumps(manifest,ensure_ascii=False))}</metadata>" if include_manifest else ""
    defs=f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{esc(scene.background)}"/><stop offset="1" stop-color="#12315E"/></linearGradient><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".55"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter></defs>'''
    els="".join(_element_svg(e) for e in scene.elements)
    text=""
    if scene.text:
        text=f'<text x="{scene.width/2}" y="{scene.height-56}" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-size="42" font-weight="700" fill="#FFFFFF">{esc(scene.text)}</text><rect x="{scene.width/2-70}" y="{scene.height-42}" width="140" height="4" rx="2" fill="{GOLD}"/>'
    audio=""
    if scene.audio:
        # waveform strip at bottom
        samples=[math.sin(i/5) for i in range(80)]; mid=scene.height-18
        pts=" ".join(f"{20+i*(scene.width-40)/79:.1f},{mid-s*10:.1f}" for i,s in enumerate(samples))
        audio=f'<g id="audio-waveform"><polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".8"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {scene.width} {scene.height}" width="{scene.width}" height="{scene.height}" role="img" aria-label="{esc(scene.title)}"><title>{esc(scene.title)}</title>{meta}{defs}<rect width="100%" height="100%" fill="url(#bg)"/><circle cx="{scene.width*0.82}" cy="{scene.height*0.18}" r="180" fill="url(#glow)"/>{els}{text}{audio}</svg>'

def bundle_svg(prompt_or_scene)->str:
    scene=parse_prompt(prompt_or_scene) if isinstance(prompt_or_scene,str) else prompt_or_scene
    if not scene.audio: scene.audio=tone_sequence()
    for e in scene.elements:
        if not e.animation: e.animation="move"
    return generate_svg(scene,include_manifest=True)

def extract_manifest(svg:str)->dict:
    m=re.search(r"<metadata>(.*?)</metadata>",svg,re.S)
    if not m: raise ValueError("no manifest")
    return json.loads(html.unescape(m.group(1)))

def template(name:str,title="NorthSVG",subtitle="")->Scene:
    name=name.lower()
    if name=="poster":
        s=Scene(title=title,width=800,height=1000,background=NAVY,text=title,elements=[Element("polygon",400,360,260,GOLD,label="compass",animation="rotate",duration=8),Element("circle",400,360,90,NAVY,label="circle")],audio=tone_sequence())
    elif name=="logo":
        s=Scene(title=title,width=600,height=600,background=NAVY,text=title,elements=[Element("polygon",300,260,280,GOLD,label="compass"),Element("circle",300,260,80,NAVY,label="circle")])
    elif name=="chart":
        vals=[40,75,55,95,70]; els=[]
        for i,v in enumerate(vals): els.append(Element("rect",140+i*130,430-v*1.6,v*1.6,GOLD if i%2==0 else "#2A9D8F",label=f"bar{i+1}",text=str(v)))
        s=Scene(title=title,width=800,height=600,background=NAVY,text=title,elements=els)
    elif name=="scene":
        s=Scene(title=title,width=800,height=600,background="#12315E",text=subtitle or title,elements=[Element("circle",640,120,110,"#F4D35E",label="sun",animation="fade"),Element("polygon",220,430,260,"#2A9D8F",label="mountain"),Element("polygon",520,450,220,"#1F7A5C",label="tree",animation="move"),Element("path",400,500,180,"#00B4D8",label="river")],audio=tone_sequence())
    else: raise ValueError(f"unknown template {name}; choose poster/logo/chart/scene")
    if subtitle and name!="scene": s.metadata["subtitle"]=subtitle
    return s

def list_templates(): return ["poster","logo","chart","scene"]

def export_html(svg:str,title="NorthSVG Studio")->str:
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>body{{margin:0;background:{NAVY};display:grid;place-items:center;min-height:100vh}}svg{{max-width:96vw;height:auto}}</style></head><body>{svg}</body></html>'

def export_react(svg:str,component="NorthSvg")->str:
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*",component): raise ValueError("component must be PascalCase")
    jsx=svg.replace("stroke-width","strokeWidth").replace("stroke-linecap","strokeLinecap").replace("text-anchor","textAnchor").replace("font-family","fontFamily").replace("font-size","fontSize").replace("font-weight","fontWeight").replace("stop-color","stopColor").replace("stop-opacity","stopOpacity").replace("class=","className=")
    return f"export default function {component}() {{\n  return (\n    {jsx}\n  );\n}}\n"

def optimize_svg(svg:str)->str:
    out=re.sub(r"<!--.*?-->","",svg,flags=re.S)
    out=re.sub(r">\s+<","><",out)
    out=re.sub(r"\s{2,}"," ",out)
    out=re.sub(r'(\d+\.\d{3,})',lambda m:f"{float(m.group(1)):.2f}",out)
    return out.strip()

def validate_svg(svg:str)->dict:
    issues=[]
    if "<script" in svg.lower(): issues.append("script tag forbidden")
    if "javascript:" in svg.lower(): issues.append("javascript URL forbidden")
    if "onload=" in svg.lower() or "onclick=" in svg.lower(): issues.append("event handler forbidden")
    try:
        root=ET.fromstring(svg)
        if not root.tag.endswith("svg"): issues.append("root is not svg")
    except Exception as e: issues.append(f"invalid XML: {e}")
    return {"valid":not issues,"issues":issues,"bytes":len(svg.encode()),"has_animation":"<animate" in svg,"has_manifest":"<metadata>" in svg}

class LLMAdapter:
    """Optional LLM scene planner; env key only, dry-run default."""
    def __init__(self,model=None):
        self.model=model or os.environ.get("OPENAI_MODEL","gpt-6.3-astra"); self.key=os.environ.get("OPENAI_API_KEY","")
    def plan(self,prompt:str,dry_run=True)->dict:
        if dry_run or not self.key:
            return {"dry_run":True,"model":self.model,"scene":parse_prompt(prompt).to_dict(),"note":"Set OPENAI_API_KEY and dry_run=False in your own integration; no network call made."}
        raise RuntimeError("Live LLM calls are intentionally left to host integration; use dry_run plan as schema.")
