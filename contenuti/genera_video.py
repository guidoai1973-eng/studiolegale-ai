import json, os, sys
proj = sys.argv[1]
os.makedirs(f"{proj}/compositions", exist_ok=True)
W,H=1080,1920
# (id, start, dur, kicker, big, line1, line2)
spec=json.load(open(sys.argv[2]))
scenes=[tuple(x) for x in spec["scenes"]]
TOTAL=spec["total"]
css_common = """
#root{position:absolute;inset:0;font-family:'Inter',sans-serif;color:var(--ink);}
.kick{position:absolute;left:130px;top:330px;width:660px;font-size:44px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);}
.big{position:absolute;left:120px;top:380px;font-family:'League Gothic',sans-serif;font-weight:400;font-size:440px;line-height:1;color:var(--gold);}
.col{position:absolute;left:130px;width:660px;display:flex;flex-direction:column;gap:36px;}
.l1{position:relative;font-size:64px;font-weight:700;line-height:1.12;}
.l2{position:relative;font-size:56px;font-weight:400;line-height:1.18;color:var(--ink2);}
.bar{position:absolute;left:130px;width:120px;height:8px;background:var(--gold);}
"""
for sid,start,dur,kick,big,l1,l2 in scenes:
    p=f"{sid}-"
    els=[]; tw=[]
    t0 = 0.0 if sid=="hook" else 0.15
    if kick:
        els.append(f'<div id="{p}kick" class="kick clip" data-start="0" data-duration="{dur}">{kick}</div>')
        tw.append(f'tl.fromTo("#{p}kick",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},0.1);')
    if big:
        fs = 440 if len(big)<=3 else (330 if len(big)<=5 else 240)
        els.append(f'<div id="{p}big" class="big clip" data-start="0" data-duration="{dur}" style="font-size:{fs}px;top:{380+(440-fs)//2}px">{big}</div>')
        tw.append(f'tl.fromTo("#{p}big",{{opacity:0,scale:0.85,transformOrigin:"0% 50%"}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.6)"}},0.25);')
        y1,y2=840,990
    elif sid in("hook","chiusura"):
        y1,y2=470,740
    else:
        y1,y2=470,760
    l1size = ' style="font-size:96px;line-height:1.05"' if sid in ("hook","chiusura") else ''
    bartop = 300 if big else y1-50
    els.append(f'<div id="{p}bar" class="bar clip" data-start="0" data-duration="{dur}" style="top:{bartop}px"></div>')
    els.append(f'<div id="{p}col" class="col" style="top:{y1}px"><div id="{p}l1" class="l1 clip" data-start="0" data-duration="{dur}"><span{l1size}>{l1}</span></div><div id="{p}l2" class="l2 clip" data-start="0" data-duration="{dur}">{l2}</div></div>')
    if sid=="hook":
        # frame 0 = thumbnail: line 1 already visible
        tw.append(f'tl.fromTo("#{p}bar",{{scaleX:0,transformOrigin:"0 50%"}},{{scaleX:1,duration:0.4,ease:"power2.out"}},0);')
        tw.append(f'tl.fromTo("#{p}l2",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},0.9);')
    else:
        tw.append(f'tl.fromTo("#{p}bar",{{scaleX:0,transformOrigin:"0 50%"}},{{scaleX:1,duration:0.4,ease:"power2.out"}},0.5);')
        tw.append(f'tl.fromTo("#{p}l1",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},0.6);')
        tw.append(f'tl.fromTo("#{p}l2",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},1.1);')
    # exit
    tw.append(f'tl.to(["#{p}l1","#{p}l2","#{p}bar"{"," + chr(34)+"#"+p+"big"+chr(34) if big else ""}{"," + chr(34)+"#"+p+"kick"+chr(34) if kick else ""}],{{opacity:0,duration:0.25,ease:"power2.in"}},{dur-0.3});')
    html=f"""<template>
  <style>{css_common}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    {chr(10).join('    '+e for e in els).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    '+t for t in tw).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(f"{proj}/compositions/{sid}.html","w").write(html)
hosts="\n".join(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>' for sid,s,d,*_ in scenes)
index=f"""<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground:#0B0B0D; --ground2:#2A1408; --ink:#FFFFFF; --ink2:#C8C8CC; --gold:#FF6A1A; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); }}
      #root {{ width:100%; height:100%; position:relative; font-family:'Inter',sans-serif;
        background: radial-gradient(120% 80% at 80% 10%, var(--ground2) 0%, var(--ground) 60%); }}
      #brand {{ position:absolute; left:130px; top:1110px; font-size:34px; font-weight:700; color:var(--ink); letter-spacing:.02em; }}
      #disclaimer {{ position:absolute; left:130px; top:1165px; width:650px; font-size:28px; line-height:1.25; color:var(--ink2); opacity:.85; }}
      #progress {{ position:absolute; left:0; top:0; height:10px; width:{W}px; background:var(--gold); transform-origin:0 50%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}
      <div id="progress" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="2"></div>
      <div id="brand" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="3">@tororosso1973</div>
      <div id="disclaimer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4">{spec.get('footer','')}</div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#progress", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {TOTAL}, ease: "none" }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{proj}/index.html","w").write(index)
