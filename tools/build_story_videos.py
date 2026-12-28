#!/usr/bin/env python3
"""Humanized storytelling feature videos for ComplyMesh.

Flat-style animated people, 3-act mini stories, story captions.
960x540, 24 fps, 14 s, silent (captions carry the story; autoplay is muted).
Run: python3 tools/build_story_videos.py [feature ...]
"""
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 960, 540, 24, 14.0
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "videos")
FD = "/usr/share/fonts/truetype/dejavu/"
def font(size, bold=False, mono=False):
    name = ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf") if mono \
        else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(FD + name, size)

BG=(16,21,29); PANEL=(23,30,41); PANEL2=(27,36,50); LINE=(62,84,96)
INK=(240,246,244); MUT=(159,198,192); TEAL=(45,212,191); TEALD=(8,127,140)
AMBER=(242,181,68); AMBERINK=(36,26,5); RED=(249,112,102); REDBG=(66,28,26)
GREEN=(50,213,131); GREENBG=(16,52,38); WARNBG=(64,44,14); PAPER=(247,245,239)
WALL=(21,28,39); FLOOR=(13,17,24)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def seg(t,a,b): return ease((t-a)/(b-a))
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
    def pill(self, x, y, s, bg, fg, size=16):
        w = self.tw(s,size,True)+28
        self.rr([x,y,x+w,y+34],9,fill=bg); self.txt((x+w/2,y+17),s,size,fg,True,anchor="mm")
        return w
    def check(self, cx, cy, r, color=GREEN, k=1.0):
        self.d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=color,width=4)
        if k>0:
            p1=(cx-r*0.45,cy); p2=(cx-r*0.1,cy+r*0.4); p3=(cx+r*0.5,cy-r*0.42)
            if k<0.4: self.d.line([p1,(lerp(p1[0],p2[0],k/0.4),lerp(p1[1],p2[1],k/0.4))],fill=color,width=5)
            else:
                self.d.line([p1,p2],fill=color,width=5)
                j=(k-0.4)/0.6; self.d.line([p2,(lerp(p2[0],p3[0],j),lerp(p2[1],p3[1],j))],fill=color,width=5)
    def shield(self, cx, cy, s=1.0, k=1.0):
        # ComplyMesh shield mark, pops in with k
        s *= 0.6+0.4*ease(k)
        pts=[(cx,cy-34*s),(cx+26*s,cy-24*s),(cx+26*s,cy+6*s),(cx,cy+34*s),(cx-26*s,cy+6*s),(cx-26*s,cy-24*s)]
        self.d.polygon(pts, fill=TEALD, outline=TEAL)
        self.d.line([(cx-13*s,cy),(cx-4*s,cy+11*s),(cx+15*s,cy-13*s)], fill=PAPER, width=max(3,int(6*s)), joint="curve")

def room(c, t, accent=TEAL):
    c.d.rectangle([0,0,W,430], fill=WALL)
    c.d.rectangle([0,430,W,H], fill=FLOOR)
    # window with soft light
    c.rr([36,36,236,196],14,fill=(26,38,52),outline=LINE,width=2)
    c.d.line([136,36,136,196],fill=LINE,width=3); c.d.line([36,116,236,116],fill=LINE,width=3)
    c.d.ellipse([168,58,204,94],fill=(250,214,120))
    # plant
    c.d.polygon([(872,430),(896,430),(890,388),(878,388)],fill=(150,96,60))
    for a in (-0.7,-0.35,0,0.35,0.7):
        x=884+52*math.sin(a); y=388-58*math.cos(a)
        c.d.line([(884,392),(x,y)],fill=(52,160,110),width=5)
        c.d.ellipse([x-11,y-8,x+11,y+8],fill=(66,190,128))
    # progress
    c.rr([40,522,920,528],3,fill=PANEL2)
    c.rr([40,522,40+max(8,880*clamp(t/DUR)),528],3,fill=accent)

def person(c, cx, base, skin, hair, shirt, mood="calm", pose="type", t=0.0, hair_style="bun", glasses=False):
    """Flat warm character seated at a desk. base = desk top y."""
    bob = math.sin(t*2.2)*2.0
    hy = base-168+bob            # head center y
    # torso
    c.rr([cx-52,hy+38,cx+52,base+6],26,fill=shirt)
    c.rr([cx-52,hy+38,cx+52,base+6],26,outline=mix(shirt,(0,0,0),0.25),width=2)
    # arms
    sh_y = hy+62
    if pose=="type":
        wob = math.sin(t*9)*4
        c.d.line([(cx-44,sh_y),(cx-30,base-16+wob)],fill=shirt,width=20)
        c.d.line([(cx+44,sh_y),(cx+30,base-16-wob)],fill=shirt,width=20)
        c.d.ellipse([cx-40,base-26+wob,cx-20,base-6+wob],fill=skin)
        c.d.ellipse([cx+20,base-26-wob,cx+40,base-6-wob],fill=skin)
    elif pose=="reach":
        c.d.line([(cx-44,sh_y),(cx-30,base-14)],fill=shirt,width=20)
        c.d.ellipse([cx-40,base-24,cx-20,base-4],fill=skin)
        c.d.line([(cx+44,sh_y),(cx+96,sh_y+6)],fill=shirt,width=20)
        c.d.ellipse([cx+88,sh_y-4,cx+108,sh_y+16],fill=skin)
    elif pose=="relief":
        c.d.line([(cx-44,sh_y),(cx-74,sh_y-34)],fill=shirt,width=20)
        c.d.line([(cx+44,sh_y),(cx+74,sh_y-34)],fill=shirt,width=20)
        c.d.ellipse([cx-84,sh_y-46,cx-64,sh_y-26],fill=skin)
        c.d.ellipse([cx+64,sh_y-46,cx+84,sh_y-26],fill=skin)
    elif pose=="think":
        c.d.line([(cx-44,sh_y),(cx-30,base-14)],fill=shirt,width=20)
        c.d.ellipse([cx-40,base-24,cx-20,base-4],fill=skin)
        c.d.line([(cx+44,sh_y),(cx+26,hy+30)],fill=shirt,width=20)
        c.d.ellipse([cx+16,hy+20,cx+36,hy+40],fill=skin)
    # neck + head
    c.d.rectangle([cx-11,hy+30,cx+11,hy+52],fill=mix(skin,(0,0,0),0.12))
    c.d.ellipse([cx-42,hy-46,cx+42,hy+46],fill=skin)
    # hair
    if hair_style=="bun":
        c.d.pieslice([cx-44,hy-52,cx+44,hy+30],180,360,fill=hair)
        c.d.ellipse([cx-16,hy-72,cx+16,hy-40],fill=hair)
    elif hair_style=="short":
        c.d.pieslice([cx-44,hy-52,cx+44,hy+22],180,360,fill=hair)
    elif hair_style=="long":
        c.rr([cx-50,hy-48,cx+50,hy+78],24,fill=hair)
        c.d.ellipse([cx-42,hy-46,cx+42,hy+46],fill=skin)
        c.d.pieslice([cx-44,hy-52,cx+44,hy+18],180,360,fill=hair)
    elif hair_style=="grey":
        c.d.pieslice([cx-44,hy-52,cx+44,hy+16],180,360,fill=(196,202,208))
    # eyes
    ey = hy+2
    if mood=="happy":
        for dx in (-17,17): c.d.arc([cx+dx-8,ey-6,cx+dx+8,ey+8],200,340,fill=(40,32,28),width=3)
    elif mood=="worried":
        for dx in (-17,17): c.d.ellipse([cx+dx-4,ey-4,cx+dx+4,ey+5],fill=(40,32,28))
        c.d.line([(cx-26,ey-16),(cx-8,ey-11)],fill=(40,32,28),width=3)
        c.d.line([(cx+26,ey-16),(cx+8,ey-11)],fill=(40,32,28),width=3)
    else:
        for dx in (-17,17): c.d.ellipse([cx+dx-4,ey-4,cx+dx+4,ey+5],fill=(40,32,28))
    if glasses:
        for dx in (-17,17): c.d.ellipse([cx+dx-14,ey-13,cx+dx+14,ey+13],outline=(30,30,34),width=3)
        c.d.line([(cx-3,ey-2),(cx+3,ey-2)],fill=(30,30,34),width=3)
    # cheeks + mouth
    c.d.ellipse([cx-34,hy+14,cx-18,hy+26],fill=(244,160,140,110))
    c.d.ellipse([cx+18,hy+14,cx+34,hy+26],fill=(244,160,140,110))
    if mood=="happy": c.d.arc([cx-15,hy+12,cx+15,hy+36],15,165,fill=(120,60,50),width=4)
    elif mood=="worried": c.d.arc([cx-12,hy+30,cx+12,hy+48],200,340,fill=(120,60,50),width=4)
    elif mood=="surprised": c.d.ellipse([cx-7,hy+20,cx+7,hy+36],fill=(120,60,50))
    else: c.d.arc([cx-12,hy+14,cx+12,hy+32],20,160,fill=(120,60,50),width=3)
    return hy

def desk_laptop(c, cx, base, screen_lines=(), screen_title="", alert=None):
    c.d.rectangle([cx-150,base,cx+150,base+14],fill=(92,66,44))
    c.d.rectangle([cx-138,base+14,cx-124,base+64],fill=(70,50,34))
    c.d.rectangle([cx+124,base+14,cx+138,base+64],fill=(70,50,34))
    # laptop
    c.rr([cx-86,base-104,cx+86,base-6],8,fill=(30,40,54),outline=LINE,width=2)
    c.rr([cx-76,base-94,cx+76,base-16],5,fill=(18,26,38))
    if screen_title: c.txt((cx-66,base-90),screen_title,14,MUT,True)
    y=base-66
    for s,col in screen_lines:
        c.txt((cx-66,y),s,15,col,mono=True); y+=22
    if alert:
        c.rr([cx-76,base-52,cx+76,base-16],5,fill=alert[1])
        c.txt((cx,base-34),alert[0],16,INK,True,anchor="mm")
    c.d.polygon([(cx-96,base-4),(cx+96,base-4),(cx+108,base+6),(cx-108,base+6)],fill=(52,66,84))

def bubble(c, x, y, s, k=1.0, color=PAPER, fg=(30,36,44)):
    if k<=0: return
    w=c.tw(s,19,True)+34
    yy=y-(1-ease(k))*14
    c.rr([x,yy,x+w,yy+44],14,fill=mix(BG,color,ease(k)))
    c.d.polygon([(x+26,yy+42),(x+44,yy+42),(x+30,yy+58)],fill=mix(BG,color,ease(k)))
    c.txt((x+w/2,yy+22),s,19,mix(BG,fg,ease(k)),True,anchor="mm")

def caption(c, t, beats):
    """beats: list of (start, end, main, sub). Bottom story caption bar."""
    c.rr([40,438,920,512],14,fill=(10,14,20),outline=LINE,width=1)
    for (a,b,main,sub) in beats:
        if a<=t<b:
            k=min(seg(t,a,a+0.45), seg(b-t,0,0.35) if t>b-0.35 else 1.0)
            c.txt((64,452),main,27,mix((10,14,20),INK,k),True)
            if sub: c.txt((64,486),sub,19,mix((10,14,20),MUT,k))
            break

def name_tag(c, cx, base, name, role, k=1.0):
    if k<=0: return
    s=f"{name} · {role}"; w=c.tw(s,17,True)+30
    c.rr([cx-w/2,base+40,cx+w/2,base+72],10,fill=mix(BG,PANEL2,ease(k)),outline=LINE)
    c.txt((cx,base+56),s,17,mix(BG,INK,ease(k)),True,anchor="mm")

def ui_card(c, x, y, w, h, title, k=1.0):
    if k<=0: return
    yy=y+(1-ease(k))*18
    c.rr([x,yy,x+w,yy+h],14,fill=PANEL,outline=LINE,width=2)
    c.d.ellipse([x+16,yy+14,x+40,yy+38],fill=TEALD)
    c.d.line([(x+21,yy+26),(x+26,yy+31),(x+35,yy+20)],fill=INK,width=3)
    c.txt((x+50,yy+16),title,19,INK,True)
    return yy

BASE=356; PX=252

# ---------------------------------------------------------------- stories
def s_extension(t):
    c=C(); room(c,t)
    mood = "calm" if t<4.6 else ("surprised" if t<7.2 else ("worried" if t<9.8 else "happy"))
    pose = "type" if t<9.8 else "relief"
    person(c,PX,BASE,(198,138,96),(38,28,24),(45,140,150),mood,pose,t,"bun")
    lines=[("Summarize this record:",INK)]
    if t>4.6: lines.append(("SSN 123-45-6789",RED if t>7.2 else INK))
    if t>5.4: lines.append(("card 4242 ... 4242",RED if t>7.2 else INK))
    alert=("Blocked before sending",REDBG) if t>7.2 else None
    desk_laptop(c,PX,BASE,lines,"AI chat",alert)
    name_tag(c,PX,BASE,"Priya","claims analyst",seg(t,0.2,0.8))
    if t<4.6: bubble(c,300,120,"Almost done with this one...",seg(t,0.8,1.4))
    if 7.2<t<11: c.shield(452,196,1.15,seg(t,7.2,7.8))
    yy=ui_card(c,560,110,360,196,"ComplyMesh stepped in",seg(t,7.4,8.1))
    if yy:
        c.pill(584,yy+58,"Blocked",RED,(60,10,8))
        c.txt((584,yy+108),"Patient ID + card caught",20,INK,True)
        c.txt((584,yy+138),"Nothing left her browser.",18,MUT)
        c.txt((584,yy+162),"Safe version ready to send.",18,GREEN)
    if t>11: c.check(452,196,26,GREEN,seg(t,11,11.7))
    caption(c,t,[
        (0,4.6,"Priya is rushing a member summary.","End of a long shift, one last record to finish."),
        (4.6,7.2,"She pastes it into an AI tool...","The patient ID and card number ride along, unnoticed."),
        (7.2,10.6,"ComplyMesh catches it before it leaves.","Blocked in her browser. Nothing was sent."),
        (10.6,14,"She sends the safe version instead.","Crisis avoided, and Priya still makes dinner."),
    ])
    return c.im

def s_links(t):
    c=C(); room(c,t)
    mood = "calm" if t<4.6 else ("surprised" if t<8.6 else "happy")
    pose = "reach" if 4.6<t<8.6 else ("relief" if t>=11 else "type")
    person(c,PX,BASE,(120,78,52),(24,20,18),(70,110,180),mood,pose,t,"short")
    lines=[("Verify your payroll:",INK)]
    if t>3.4: lines.append(("paypa1-secure.xyz", (143,216,255)))
    alert=("Link stopped",WARNBG) if t>6.4 else None
    desk_laptop(c,PX,BASE,lines,"AI answer",alert)
    name_tag(c,PX,BASE,"Marcus","finance ops lead",seg(t,0.2,0.8))
    if t<4.6: bubble(c,300,120,"Payroll day. No time to waste.",seg(t,0.8,1.4))
    if 6.4<t<11: c.shield(452,196,1.15,seg(t,6.4,7.0))
    yy=ui_card(c,560,110,360,196,"Wait. Check that link.",seg(t,6.6,7.3))
    if yy:
        c.pill(584,yy+58,"Don't open",AMBER,AMBERINK)
        c.txt((584,yy+108),"Fake payroll login page",20,INK,True)
        c.txt((584,yy+138),"One letter off the real site.",18,MUT)
        c.txt((584,yy+162),"Marcus closes the tab.",18,GREEN)
    if t>11: c.check(452,196,26,GREEN,seg(t,11,11.7))
    caption(c,t,[
        (0,4.6,"Marcus is racing to fix a payroll login.","The AI assistant hands him a helpful link."),
        (4.6,6.4,"He clicks without a second thought...","It looks right. It is one letter off."),
        (6.4,10.6,"ComplyMesh stops the click.","A fake login page, caught at the moment of the click."),
        (10.6,14,"Payroll stays safe. Marcus exhales.","The real site takes ten seconds longer."),
    ])
    return c.im

def s_gateway(t):
    c=C(); room(c,t)
    mood = "calm" if t<5 else ("worried" if t<9.4 else "happy")
    pose = "type" if t<11 else "relief"
    person(c,PX,BASE,(232,184,150),(90,58,34),(96,84,170),mood,pose,t,"short",glasses=True)
    lines=[("app -> AI model",INK)]
    if t>4.2: lines.append(("customer emails...",RED if 6<t<9.4 else INK))
    if t>9.4: lines=[("app -> AI model",INK),("emails redacted",GREEN)]
    alert=("403 · held at gateway",REDBG) if 6<t<9.4 else None
    desk_laptop(c,PX,BASE,lines,"his app",alert)
    name_tag(c,PX,BASE,"Dev","developer",seg(t,0.2,0.8))
    if t<4.6: bubble(c,300,120,"Ship it before standup!",seg(t,0.8,1.4))
    # packets travelling right
    for i in range(3):
        tt=(t*0.55+i*0.33)%1.0
        if 3.4<t<12.6:
            x=lerp(430,560,tt); y=210+((i%2)*46-23)
            col=RED if (6<t<9.4 and i==1) else TEAL
            c.rr([x,y,x+34,y+24],6,fill=col)
    if 6<t<11: c.shield(548,196,1.0,seg(t,6,6.6))
    yy=ui_card(c,600,110,320,196,"AI gateway",seg(t,6.2,6.9))
    if yy:
        c.txt((624,yy+60),"Allowed  ·  summary",18,GREEN)
        c.txt((624,yy+92),"Redacted  ·  emails",18,AMBER)
        c.txt((624,yy+124),"Blocked  ·  raw dump",18,RED)
        c.txt((624,yy+158),"Same policy as the browser.",17,MUT)
    if t>11.4: c.check(472,196,24,GREEN,seg(t,11.4,12.1))
    caption(c,t,[
        (0,4.6,"Dev ships an AI feature before standup.","His app sends customer data to a model."),
        (4.6,6.0,"Some of that data should never leave...","No human ever sees the prompt. It is just code."),
        (6.0,10.6,"The gateway checks every call.","Safe parts pass, emails are redacted, the raw dump stops."),
        (10.6,14,"Dev ships on time, safely.","One policy for people and for apps."),
    ])
    return c.im

def s_packs(t):
    c=C(); room(c,t)
    mood = "worried" if t<5 else ("calm" if t<10.6 else "happy")
    pose = "think" if t<5 else ("reach" if t<10.6 else "relief")
    person(c,PX,BASE,(168,110,78),(30,24,22),(180,96,70),mood,pose,t,"long")
    desk_laptop(c,PX,BASE,[("US · EU · India",INK),("3 rulebooks?!",AMBER if t<5 else GREEN)],"her teams")
    name_tag(c,PX,BASE,"Ana","compliance officer",seg(t,0.2,0.8))
    if t<4.6: bubble(c,300,120,"Three countries, three rulebooks...",seg(t,0.8,1.4))
    yy=ui_card(c,540,96,380,224,"Policy packs",seg(t,4.8,5.5))
    if yy:
        packs=[("United States","HIPAA",5.6),("European Union","EU AI Act",7.2),("India","RBI / SEBI",8.8)]
        for i,(a,b,at) in enumerate(packs):
            y=yy+56+i*54; on=t>at
            c.rr([564,y,896,y+44],10,fill=PANEL2,outline=TEAL if on else LINE,width=2)
            c.txt((582,y+22),a,18,INK,True,anchor="lm")
            c.txt((762,y+22),b,15,MUT,anchor="lm")
            # toggle
            c.rr([838,y+10,884,y+34],12,fill=GREEN if on else (70,86,102))
            kx=866 if on else 852
            c.d.ellipse([kx-10,y+12,kx+10,y+32],fill=PAPER)
    if t>11: c.check(470,196,26,GREEN,seg(t,11,11.7))
    caption(c,t,[
        (0,4.8,"Ana's teams work in three countries.","Each one answers to a different rulebook."),
        (4.8,10.6,"She switches on a pack per team.","HIPAA, the EU AI Act, RBI and SEBI. No code changes."),
        (10.6,14,"Local rules, enforced locally.","Ana stops being the human firewall."),
    ])
    return c.im

def s_audit(t):
    c=C(); room(c,t)
    mood = "calm" if t<4.6 else ("worried" if t<8 else "happy")
    pose = "think" if 4.6<t<10.6 else ("relief" if t>=11 else "type")
    person(c,PX,BASE,(140,92,62),(196,202,208),(60,130,110),mood,pose,t,"grey",glasses=True)
    lines=[("Q: what happened",INK),("   in March?",INK)]
    if t>8: lines=[("214 decisions",GREEN),("all accounted for",GREEN)]
    desk_laptop(c,PX,BASE,lines,"audit day")
    name_tag(c,PX,BASE,"Ruth","auditor",seg(t,0.2,0.8))
    if t<4.6: bubble(c,296,120,"Show me March. All of it.",seg(t,0.8,1.4))
    yy=ui_card(c,540,96,380,224,"Evidence trail",seg(t,5.2,5.9))
    if yy:
        rows=[("#1041 allowed","9:02",6.0),("#1042 blocked","9:14",7.2),("#1043 redacted","9:31",8.4)]
        for i,(a,b,at) in enumerate(rows):
            if t<at: continue
            y=yy+58+i*50; k=seg(t,at,at+0.5)
            c.rr([564,y,896,y+40],9,fill=mix(PANEL,PANEL2,k),outline=LINE)
            c.txt((582,y+20),a,17,mix(PANEL,INK,k),True,anchor="lm")
            c.txt((812,y+20),b,16,mix(PANEL,MUT,k),anchor="lm")
            if i<2 and t>at+0.8: c.d.line([(586,y+40),(586,y+50)],fill=TEAL,width=3)
        if t>9.6: c.txt((564,yy+212),"Hash-chained. Tamper-evident.",16,TEAL,True)
    if t>11.4: c.check(470,196,26,GREEN,seg(t,11.4,12.1))
    caption(c,t,[
        (0,4.8,"Audit day. Ruth asks about March.","\"Show me every AI decision your team made.\""),
        (4.8,8.0,"Most teams would start digging...","Screenshots, tickets, guesswork."),
        (8.0,10.8,"Every decision is already recorded.","Allowed, blocked, redacted. Sealed in a hash chain."),
        (10.8,14,"Ruth gets her answer in minutes.","Evidence, not excuses."),
    ])
    return c.im

def s_local(t):
    c=C(); room(c,t)
    mood = "worried" if t<5 else ("calm" if t<10.6 else "happy")
    pose = "think" if t<5 else ("reach" if t<10.6 else "relief")
    person(c,PX,BASE,(210,158,118),(52,40,30),(84,120,90),mood,pose,t,"short")
    lines=[("detection: on device",GREEN if t>5 else INK)]
    if t>6: lines.append(("data sent out: none",GREEN))
    desk_laptop(c,PX,BASE,lines,"Sam's laptop")
    name_tag(c,PX,BASE,"Sam","IT admin",seg(t,0.2,0.8))
    if t<4.6: bubble(c,292,120,"Another tool that phones home?",seg(t,0.8,1.4))
    # building boundary
    if t>4.8:
        k=seg(t,4.8,5.6)
        c.rr([96,86,560,420],18,outline=mix(WALL,TEAL,k),width=3)
        c.pill(120,98,"Your building",mix(WALL,GREENBG,k),mix(WALL,GREEN,k),15)
    # vendor cloud outside, crossed
    yy=ui_card(c,620,130,300,150,"Vendor cloud",seg(t,5.4,6.1))
    if yy:
        c.txt((644,yy+62),"prompts",18,MUT); c.txt((644,yy+92),"documents",18,MUT)
        if t>7:
            k=seg(t,7,7.6)
            c.d.line([(640,yy+52),(640+260*k,yy+124)],fill=RED,width=6)
            c.d.line([(640,yy+124),(640+260*k,yy+52)],fill=RED,width=6)
    if 7.6<t<11: c.shield(590,300,1.0,seg(t,7.6,8.2))
    if t>11: c.check(470,196,26,GREEN,seg(t,11,11.7))
    caption(c,t,[
        (0,4.8,"Sam has seen this movie before.","Security tools that ship your data to their cloud."),
        (4.8,10.6,"ComplyMesh checks data where it sits.","Detection runs on the device. Prompts stay home."),
        (10.6,14,"Sam approves it for the whole company.","Protection without another copy of your data."),
    ])
    return c.im

SCENES = {
    "browser-extension": s_extension,
    "malicious-links": s_links,
    "ai-gateway": s_gateway,
    "policy-packs": s_packs,
    "audit-evidence": s_audit,
    "local-first": s_local,
}

def render(name):
    fn = SCENES[name]
    out = os.path.join(OUT, name + ".mp4")
    cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
           "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
           "-crf","23","-preset","medium","-movflags","+faststart",out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR*FPS)):
        p.stdin.write(fn(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    fn(2.2).save(os.path.join(OUT, name + "-poster.jpg"), quality=88)
    print(name, os.path.getsize(out)//1024, "KB")

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENES)
    for n in names: render(n)
