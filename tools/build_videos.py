#!/usr/bin/env python3
"""Render one short animated demo video per ComplyMesh feature.

Programmatic UI animation with PIL, piped to ffmpeg (H.264 MP4).
960x540, 24 fps, 8 s, muted, loop-friendly. Poster JPG per video.
Run: python3 tools/build_videos.py [feature ...]
"""
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 960, 540, 24, 8.0
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "videos")
FD = "/usr/share/fonts/truetype/dejavu/"
def font(size, bold=False, mono=False):
    name = ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf") if mono \
        else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(FD + name, size)

# Console theme
BG=(16,21,29); PANEL=(23,30,41); PANEL2=(27,36,50); LINE=(62,84,96)
INK=(240,246,244); MUT=(159,198,192); TEAL=(45,212,191); TEALD=(8,127,140)
AMBER=(242,181,68); AMBERINK=(36,26,5); RED=(249,112,102); REDBG=(66,28,26)
GREEN=(50,213,131); GREENBG=(16,52,38); WARNBG=(64,44,14); PAPER=(247,245,239)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def seg(t, a, b): return ease((t-a)/(b-a))          # eased 0..1 across [a,b]
def fade(t, a, b=0.45): return clamp((t-a)/b)        # linear in
def lerp(a,b,k): return a+(b-a)*k
def mix(c1,c2,k): return tuple(int(lerp(a,b,k)) for a,b in zip(c1,c2))

class C:
    def __init__(self):
        self.im = Image.new("RGB",(W,H),BG); self.d = ImageDraw.Draw(self.im,"RGBA")
    def rr(self, box, r=12, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)
    def txt(self, xy, s, size=22, color=INK, bold=False, mono=False, anchor="la"):
        self.d.text(xy, s, font=font(size,bold,mono), fill=color, anchor=anchor)
    def tw(self, s, size=22, bold=False, mono=False):
        return self.d.textlength(s, font=font(size,bold,mono))
    def pill(self, x, y, s, bg, fg, size=17):
        w = self.tw(s,size,True)+30
        self.rr([x,y,x+w,y+36],9,fill=bg); self.txt((x+w/2,y+18),s,size,fg,True,anchor="mm")
        return w
    def caption(self, t, s, sub=None):
        a = fade(t,0.15)
        col = mix(BG,INK,a)
        self.txt((56,448), s, 30, col, True)
        if sub: self.txt((56,490), sub, 20, mix(BG,MUT,a))
    def header(self, title, t):
        self.rr([40,32,920,92],12,fill=PANEL,outline=LINE)
        self.d.ellipse([62,47,92,77],fill=TEALD)
        self.d.line([69,62,76,69],fill=INK,width=4); self.d.line([76,69,86,54],fill=INK,width=4)
        self.txt((108,48), title, 24, INK, True)
        k = seg(t,0.1,0.7)
        w = self.pill(920-158,44,"ComplyMesh on",mix(PANEL,GREENBG,k),mix(PANEL,GREEN,k),16)
        # progress
        self.rr([40,518,920,524],3,fill=PANEL2)
        self.rr([40,518,40+880*clamp(t/DUR),524],3,fill=TEAL)
    def cursor(self, x, y, click=0.0):
        if click>0:
            r = 8+26*click; self.d.ellipse([x-r,y-r,x+r,y+r],outline=AMBER+(int(200*(1-click)),),width=3)
        self.d.polygon([(x,y),(x,y+30),(x+9,y+22),(x+14,y+34),(x+19,y+31),(x+14,y+20),(x+24,y+20)],fill=PAPER,outline=BG)
    def check(self, cx, cy, r, color=GREEN, k=1.0):
        self.d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=color,width=4)
        if k>0:
            p1=(cx-r*0.45,cy); p2=(cx-r*0.1,cy+r*0.4); p3=(cx+r*0.5,cy-r*0.42)
            if k<0.4: self.d.line([p1,(lerp(p1[0],p2[0],k/0.4),lerp(p1[1],p2[1],k/0.4))],fill=color,width=5)
            else:
                self.d.line([p1,p2],fill=color,width=5)
                j=(k-0.4)/0.6; self.d.line([p2,(lerp(p2[0],p3[0],j),lerp(p2[1],p3[1],j))],fill=color,width=5)

def typed(s, t, a, b):
    n = int(len(s)*clamp((t-a)/(b-a))); return s[:n]

# ---------------------------------------------------------------- scenes
def s_prompt(t):
    c=C(); c.header("Browser extension  ·  chat.example-ai.com",t)
    c.rr([40,116,920,404],14,fill=PANEL,outline=LINE)
    c.d.ellipse([66,142,104,180],fill=TEALD); c.txt((85,151),"E",20,INK,True,anchor="ma")
    c.rr([120,138,880,214],12,fill=PANEL2)
    line1 = typed("Summarize this member record:",t,0.4,1.6)
    c.txt((144,152),line1,23)
    if t>1.6:
        s2 = typed("SSN 123-45-6789, card 4242 4242 4242 4242",t,1.6,3.0)
        c.txt((144,184),s2,23,mono=True)
    # scan sweep
    if 3.0<t<3.9:
        x = lerp(120,880,seg(t,3.0,3.9))
        c.d.rectangle([x-3,132,x+3,220],fill=TEAL+(200,))
    if t>=3.9:
        k=seg(t,3.9,4.3)
        full="SSN 123-45-6789, card 4242 4242 4242 4242"
        for (a,b) in [(0,15),(17,42)]:
            x=144+c.tw(full[:a],23,mono=True); w=c.tw(full[a:b],23,mono=True)
            c.rr([x-4,180,x+w+4,212],6,outline=mix(PANEL2,RED,k),width=3)
    if t>=4.4:
        y=lerp(300,238,seg(t,4.4,4.9))
        c.rr([120,y,880,y+104],12,fill=REDBG,outline=RED)
        c.pill(144,y+18,"Blocked",RED,(60,10,8))
        c.txt((270,y+20),"Sensitive data stopped before it left",23,INK,True)
        if t>5.1: c.txt((144,y+62),"SSN + payment card  ·  policy data-handling v3  ·  nothing was sent",19,MUT)
    if t>=6.2:
        c.pill(120,362,"Audit #1042 · hash-chained",GREENBG,GREEN,16)
        c.check(852,380,17,GREEN,seg(t,6.5,7.1))
    c.caption(t,"The prompt is stopped in the browser.","Allow, warn, block or redact, before the provider sees it.")
    return c.im

def s_links(t):
    c=C(); c.header("Malicious-link protection",t)
    c.rr([40,116,920,404],14,fill=PANEL,outline=LINE)
    c.d.ellipse([66,142,104,180],fill=(70,86,102)); c.txt((85,152),"AI",16,INK,True,anchor="ma")
    c.rr([120,138,880,206],12,fill=PANEL2)
    c.txt((144,152),typed("Your account needs attention. Verify here:",t,0.4,1.8),23)
    if t>1.6:
        c.txt((144,180),"paypa1-secure-login.example.xyz/verify",21,(143,216,255),mono=True)
        c.d.line([144,208,144+c.tw("paypa1-secure-login.example.xyz/verify",21,mono=True),208],fill=(143,216,255),width=2)
    # cursor to link, click at 2.9
    if 2.2<t<4.0:
        k=seg(t,2.2,2.9); x=lerp(760,420,k); y=lerp(360,196,k)
        click = clamp((t-2.9)/0.5) if t>2.9 else 0
        c.cursor(x,y,click if t<3.5 else 0)
    if t>=3.4:
        k=seg(t,3.4,3.9); y=lerp(320,222,k)
        c.rr([120,y,880,y+140],12,fill=WARNBG,outline=AMBER)
        c.pill(144,y+16,"Link blocked",AMBER,AMBERINK)
        c.txt((330,y+18),"This looks like a phishing impersonation",23,INK,True)
        if t>4.2:
            c.txt((144,y+60),"Real destination: paypa1-secure-login.example.xyz, not PayPal",19,MUT)
            c.rr([144,y+92,300,y+130],8,fill=PAPER); c.txt((222,y+100),"Don't open",19,AMBERINK,True,anchor="ma")
            c.rr([316,y+92,500,y+130],8,outline=AMBER,width=2); c.txt((408,y+100),"Proceed anyway",19,AMBER,True,anchor="ma")
    if 5.2<t<6.4:
        k=seg(t,5.2,5.9); c.cursor(lerp(620,228,k),lerp(300,352,k), clamp((t-5.9)/0.5) if t>5.9 else 0)
    if t>=6.4:
        c.pill(120,366,"Override is explicit + audit-logged",GREENBG,GREEN,16)
        c.check(852,384,15,GREEN,seg(t,6.7,7.3))
    c.caption(t,"Bad links stop at the click.","The real destination and the reasons, shown in plain language.")
    return c.im

def s_gateway(t):
    c=C(); c.header("AI gateway  ·  one policy for apps and APIs",t)
    src=[("Your app",150),("IDE / CLI",250),("Internal API",350)]
    for i,(name,y) in enumerate(src):
        k=seg(t,0.3+i*0.25,0.8+i*0.25); x=lerp(-160,56,k)
        c.rr([x,y-34,x+196,y+34],12,fill=PANEL,outline=LINE)
        c.txt((x+98,y-13),name,21,INK,True,anchor="ma")
    # gateway box
    k=seg(t,1.0,1.6); c.rr([392,150,592,380],14,fill=mix(BG,PANEL2,k),outline=TEAL,width=2)
    c.txt((492,176),"ComplyMesh",24,INK,True,anchor="ma"); c.txt((492,210),"gateway",24,TEAL,True,anchor="ma")
    c.txt((492,258),"policy check",18,MUT,anchor="ma")
    c.txt((492,286),"per-team keys",18,MUT,anchor="ma")
    c.txt((492,314),"budgets",18,MUT,anchor="ma")
    # provider
    c.rr([724,196,912,334],12,fill=PANEL,outline=LINE)
    c.txt((818,232),"AI provider",22,INK,True,anchor="ma"); c.txt((818,266),"only clean",18,MUT,anchor="ma")
    c.txt((818,292),"requests arrive",18,MUT,anchor="ma")
    # packets
    def packet(t0,y,color,label=None,stop=False):
        if t<t0: return
        end = 392 if stop else 724
        x = lerp(252,end,seg(t,t0,t0+1.5))
        c.d.ellipse([x-11,y-11,x+11,y+11],fill=color)
        if label and t>t0+1.5:
            lx,anch = (x-18,'ra') if stop else (x+18,'la')
            c.txt((lx,y-34),label,18,color,True,anchor=anch)
    packet(1.8,150,GREEN,"allowed")
    packet(2.7,250,RED,"403 blocked",stop=True)
    packet(3.9,350,AMBER,"redacted")
    if t>=5.6:
        c.pill(56,392,"Same rules as the browser, for systems too",GREENBG,GREEN,16)
    c.caption(t,"Apps and APIs get the same policy.","Per-team keys, budgets, and response scanning included.")
    return c.im

def s_packs(t):
    c=C(); c.header("Policy packs  ·  local rules per team",t)
    packs=[("United States","HIPAA health","MRN blocked · PHI redacted",0.6),
           ("European Union","EU AI Act","Biometrics blocked · screening warned",2.2),
           ("India","Financial services","IBAN + CVV blocked · finance redacted",3.8)]
    for i,(region,name,rule,t0) in enumerate(packs):
        x=56+i*292; k=seg(t,t0,t0+0.6)
        c.rr([x,140,x+268,340],14,fill=PANEL,outline=mix(LINE,TEAL,k),width=2)
        c.txt((x+24,162),region,18,MUT,True)
        c.txt((x+24,196),name,22,INK,True)
        # toggle
        tx=x+24; c.rr([tx,244,tx+64,276],16,fill=mix(PANEL2,TEALD,k))
        cx=lerp(tx+16,tx+48,k); c.d.ellipse([cx-12,248,cx+12,272],fill=PAPER)
        if k>0.6: c.txt((tx+78,248),"Enabled",19,GREEN,True)
        if t>t0+0.7:
            words=rule.split(" · ")
            c.txt((x+24,292),words[0],18,TEAL)
            if len(words)>1: c.txt((x+24,318),words[1],18,TEAL)
    if t>=5.4:
        c.pill(56,366,"Packs only tighten the base policy, never weaken it",GREENBG,GREEN,16)
    c.caption(t,"Switch on the rules your regulator expects.","US HIPAA, EU AI Act, and India RBI / SEBI packs, per team.")
    return c.im

def s_audit(t):
    c=C(); c.header("Audit evidence  ·  hash-chained decisions",t)
    rows=[("10:02","Prompt blocked","SSN to external AI",RED,"9f2c…a41b"),
          ("10:05","Link warning shown","lookalike domain",AMBER,"7d0e…c883"),
          ("10:05","Override forced","by employee, deliberate",AMBER,"b811…02fe"),
          ("10:09","Prompt allowed","no sensitive data",GREEN,"44aa…9d10")]
    for i,(time,what,why,col,h) in enumerate(rows):
        t0=0.6+i*1.05; k=seg(t,t0,t0+0.55); y=132+i*58
        x=lerp(120,56,k)
        c.rr([x,y,x+848,y+50],10,fill=PANEL,outline=LINE)
        c.d.ellipse([x+18,y+17,x+38,y+37],fill=col)
        c.txt((x+54,y+14),time,18,MUT,mono=True)
        c.txt((x+140,y+13),what,21,INK,True)
        c.txt((x+420,y+15),why,18,MUT)
        c.txt((x+848-24,y+15),h,18,TEAL,mono=True,anchor="ra")
        if i>0 and t>t0:
            c.d.line([88,y-12,88,y],fill=TEAL,width=3)
    if t>=5.2:
        c.pill(56,368,"Chain verified · tamper-evident",GREENBG,GREEN,16)
        c.check(852,386,15,GREEN,seg(t,5.5,6.2))
    c.caption(t,"Every decision becomes evidence.","What AI touched, what was stopped, who overrode. One report.")
    return c.im

def s_local(t):
    c=C(); c.header("Local-first privacy",t)
    # device boundary
    k=seg(t,0.3,0.9)
    c.rr([56,130,600,404],16,outline=mix(BG,TEAL,k),width=3)
    c.pill(80,148,"Your environment",TEALD,INK,16)
    items=[("Prompt scan","in the browser",1.2),("Link check","no external lookup",2.2),("Audit log","hosts + hashes only",3.2)]
    for i,(a,b,t0) in enumerate(items):
        kk=seg(t,t0,t0+0.5); y=216+i*62; x=lerp(40,84,kk)
        c.rr([x,y,x+488,y+50],10,fill=PANEL,outline=LINE)
        c.check(x+30,y+25,13,GREEN,seg(t,t0+0.3,t0+0.8))
        c.txt((x+58,y+12),a,21,INK,True); c.txt((x+300,y+14),b,18,MUT)
    # outside cloud
    c.rr([680,180,912,330],16,fill=PANEL,outline=LINE)
    c.txt((796,214),"Vendor cloud",22,MUT,True,anchor="ma")
    c.txt((796,250),"no prompt",18,MUT,anchor="ma"); c.txt((796,276),"telemetry",18,MUT,anchor="ma")
    if t>=4.2:
        kk=seg(t,4.2,4.8)
        c.d.line([716,206,876,304],fill=mix(PANEL,RED,kk),width=6)
        c.d.line([876,206,716,304],fill=mix(PANEL,RED,kk),width=6)
    if t>=5.2:
        c.pill(680,352,"Data stays put",GREENBG,GREEN,16)
    c.caption(t,"Detection runs where the data is.","No external URL lookups. No prompt telemetry to a vendor.")
    return c.im

SCENES = {
 "browser-extension": s_prompt,
 "malicious-links": s_links,
 "ai-gateway": s_gateway,
 "policy-packs": s_packs,
 "audit-evidence": s_audit,
 "local-first": s_local,
}

def render(name, fn):
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, name + ".mp4")
    poster = os.path.join(OUT, name + "-poster.jpg")
    cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
           "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
           "-crf","23","-preset","medium","-movflags","+faststart", mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frames = int(FPS*DUR)
    for i in range(frames):
        t = i/FPS
        im = fn(t)
        if i == int(FPS*6.8): im.save(poster, quality=82)
        proc.stdin.write(im.tobytes())
    proc.stdin.close(); proc.wait()
    print(name, os.path.getsize(mp4)//1024, "KB", "poster", os.path.getsize(poster)//1024, "KB")

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names: render(n, SCENES[n])
