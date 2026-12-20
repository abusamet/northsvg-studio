# SPDX-License-Identifier: MIT
import argparse,json,sys
from .core import *
def main(argv=None):
 p=argparse.ArgumentParser(prog="northsvg-studio",description="Unified SVG image/animation/text/audio generator")
 sub=p.add_subparsers(dest="cmd",required=True)
 for name in ["demo","generate","template","validate","optimize","export","audio"]:
  sp=sub.add_parser(name); sp.add_argument("prompt",nargs="?",default="gold compass center and red circle left, animate, music \"NorthSVG\""); sp.add_argument("--out",default=""); sp.add_argument("--format",choices=["svg","html","react"],default="svg")
 a=p.parse_args(argv)
 if a.cmd=="template": scene=template(a.prompt if a.prompt in list_templates() else "poster",title="NorthSVG Studio"); svg=generate_svg(scene)
 elif a.cmd=="audio": svg=waveform_svg()
 elif a.cmd in ("demo","generate"): svg=bundle_svg(a.prompt)
 elif a.cmd=="validate":
  svg=open(a.prompt).read() if a.prompt.endswith(".svg") else bundle_svg(a.prompt); print(json.dumps(validate_svg(svg),indent=2)); return 0
 elif a.cmd=="optimize":
  svg=optimize_svg(open(a.prompt).read() if a.prompt.endswith(".svg") else bundle_svg(a.prompt))
 else:
  svg=bundle_svg(a.prompt)
  if a.format=="html": svg=export_html(svg)
  elif a.format=="react": svg=export_react(svg)
 if a.out:
  with open(a.out,"w") as f: f.write(svg)
  print(f"Wrote {a.out} ({len(svg)} bytes)")
 else: print(svg)
 return 0
if __name__=="__main__": sys.exit(main())
