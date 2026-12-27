"""用法：python draw_unet.py [输出目录]。一份图元列表，同时画成 matplotlib（PNG/SVG/PDF）和原生 PPTX。单位英寸，原点左下。"""
import os,sys,io,numpy as np,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,FancyArrowPatch,Ellipse,Polygon
from matplotlib import colormaps,font_manager
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else R
plt.rcParams.update({"font.family":[f for f in ("Times New Roman","Liberation Serif","DejaVu Serif") if f in font_manager.get_font_names()][:1],"mathtext.fontset":"stix","svg.fonttype":"none","pdf.fonttype":42})
D=np.load(R+"/features.npz")
INK="#111111";BLUE="#9DC3E6";GREEN="#A9D18E";ORANGE="#F4B183";YEL="#FFE699";PUR="#CDB5E0";GREY="#E4E4E4";RED="#F19C99"
FW,FH=13.8,6.5
P=[]
def rect(x,y,w,h,fc,lw=1.1,r=0,ec=INK,dash=False,z=2):P.append(("rect",x,y,w,h,fc,lw,r,ec,dash,z))
def img(k,x,y,w,h,z=3):P.append(("img",k,x,y,w,h,z))
def arr(*pts,lw=1.4,dash=False,head=True,c=INK):
    P.append(("arr",pts,lw,dash,head,c))
def txt(s,x,y,sz=12,ha="center",va="center",rot=0,it=False,b=False,c=INK):P.append(("txt",s,x,y,sz,ha,va,rot,it,b,c))
def circ(x,y,r,s,fc="white"):P.append(("circ",x,y,r,fc));txt(s,x,y,12)
cm=colormaps["YlGnBu_r"]
IM={}
def tile(name,a):
    lo,hi=np.percentile(a,1),np.percentile(a,99.5);IM[name]=(cm(np.clip((a-lo)/(hi-lo+1e-9),0,1))[...,:3]*255).astype("uint8")
g=D["input"];IM["input"]=np.repeat((np.clip((g-g.min())/(np.percentile(g,99.8)-g.min()),0,1)*255).astype("uint8")[...,None],3,2)
pal=np.array([[20,24,40],[91,155,213],[244,150,80]],"uint8");IM["pred"]=pal[D["pred"]]
SZ=[1.12,.86,.68,.54,.44];CH=[6,12,24,48,96];RES=[128,64,32,16,8];Y=[5.50,4.08,2.91,1.95,1.12];BW=.32;OFF=.065;N=4
def stack(name,cx,cy,s):
    """真实特征图叠放：最前面一张在左下，后面的往右上错开"""
    a=D[name];q=SZ[s];w0=cx-q/2-OFF*(N-1)/2;y0=cy-q/2-OFF*(N-1)/2
    for i in range(N-1,-1,-1):
        k=f"{name}_{i}";tile(k,a[i]);img(k,w0+OFF*i,y0+OFF*i,q,q)
    return w0,y0,q+OFF*(N-1)
def dims(cx,y,s):txt(f"{CH[s]}×{RES[s]}×{RES[s]}",cx,y-.12,10.5)
ex=1.82;enc={}
rect(.2,Y[0]-.56,1.12,1.12,"white");img("input",.2,Y[0]-.56,1.12,1.12)
txt("Input",.76,Y[0]+.72,13);txt("1×128×128",.76,Y[0]-.68,10.5)
arr((1.34,Y[0]),(ex-BW/2-.02,Y[0]))
x=ex
for s in range(5):
    fc=BLUE if s<4 else ORANGE
    h=SZ[s]+(.12 if s<3 else .14)
    rect(x-BW/2,Y[s]-h/2,BW,h,fc);txt("Block",x,Y[s],12 if s<3 else 11,rot=90)
    q=SZ[s]+OFF*(N-1);cx=x+BW/2+.17+q/2
    arr((x+BW/2+.01,Y[s]),(cx-q/2-.02,Y[s]))
    w0,y0,qq=stack(["e1","e2","e3","e4","b"][s],cx,Y[s],s);enc[s]=(cx,w0,y0,qq)
    if s<4:
        ny=Y[s+1]+(SZ[s+1]+(.12 if s+1<3 else .14))/2
        arr((cx,y0-.03),(cx,ny+.02));txt("pool",cx-.06,(y0+ny)/2,10.5,ha="right",it=True)
        txt(f"{CH[s]}×{RES[s]}×{RES[s]}",w0-.02 if s else w0-.02,y0-.11,10.5,ha="left") if False else txt(f"{CH[s]}×{RES[s]}×{RES[s]}",w0+qq/2,y0+qq+.11,10.5)
    else: dims(cx,y0,4)
    x=cx
up=enc[4][0];src_top=enc[4][2]+enc[4][3]
for s in [3,2,1,0]:
    cx=up;r=.135
    circ(cx,Y[s],r,"C")
    arr((cx,src_top+.03),(cx,Y[s]-r-.01));txt("up",cx+.06,(src_top+Y[s]-r)/2,10.5,ha="left",it=True)
    e=enc[s];arr((e[1]+e[3]+.03,Y[s]),(cx-r-.01,Y[s]),dash=True)
    bx=cx+r+.17+BW/2;h=SZ[s]+(.12 if s<3 else .14)
    arr((cx+r+.01,Y[s]),(bx-BW/2-.01,Y[s]))
    rect(bx-BW/2,Y[s]-h/2,BW,h,GREEN);txt("Block",bx,Y[s],12 if s<3 else 11,rot=90)
    q=SZ[s]+OFF*(N-1);sx=bx+BW/2+.17+q/2
    arr((bx+BW/2+.01,Y[s]),(sx-q/2-.02,Y[s]))
    w0,y0,qq=stack(f"d{s+1}",sx,Y[s],s)
    txt(f"{CH[s]}×{RES[s]}×{RES[s]}",(w0+qq+.07) if s else w0+qq/2,(Y[s]-.1) if s else y0-.12,10.5,ha="left" if s else "center")
    up=sx;src_top=y0+qq
last=w0+qq
# 输出
ox=last+.88
rect(last+.27,Y[0]-.5,.32,1.0,YEL);txt("1×1, K = 3",last+.43,Y[0],11,rot=90)
arr((last+.03,Y[0]),(last+.26,Y[0]));arr((last+.6,Y[0]),(ox-.02,Y[0]))
rect(ox,Y[0]-.56,1.12,1.12,"white");img("pred",ox,Y[0]-.56,1.12,1.12)
txt("Argmax mask",ox+.56,Y[0]+.72,12);txt("128×128",ox+.56,Y[0]-.68,10.5)
for i,(n,c) in enumerate([("background","#141828"),("nucleus","#5B9BD5"),("boundary","#F49650")]):
    yy=Y[0]-.92-.2*i;rect(ox+.1,yy-.06,.13,.13,c,.7);txt(n,ox+.3,yy,10.5,ha="left")
txt("skip connection (copy)",(enc[0][1]+enc[0][3]+cx)/2,Y[0]+.13,11,it=True)
txt("(a)  Tiny U-Net",.20,4.34,12,ha="left")
txt("Pool: 2×2, stride 2",.20,4.03,11,ha="left")
txt("C: concatenate",.20,3.78,11,ha="left")
txt("Scores: 3×128×128",13.57,3.80,11,ha="right")
txt("Mask: argmax over classes",13.57,3.55,11,ha="right")
# (b) Conv Block 放大
bx0,by0=.2,.42;bw,bh=2.95,1.5
rect(bx0,by0,bw,bh,"#EDF3FA",1.0,r=.08)
txt("(b)  Block",bx0+bw/2,by0-.2,13)
xx=bx0+.42
arr((bx0-.0+.04,by0+bh/2),(xx-.13,by0+bh/2))
for i,(n,c) in enumerate([("Conv 3×3",BLUE),("BN",YEL),("ReLU",RED)]*2):
    rect(xx-.12,by0+.22,.27,bh-.44,c,1.0);txt(n,xx+.015,by0+bh/2,11,rot=90)
    nx=xx+.4
    arr((xx+.15,by0+bh/2),((nx-.13) if i<5 else bx0+bw-.04,by0+bh/2),lw=1.1);xx=nx
# (c) 拼接放大
cx0,cy0=9.45,.42;cw,chh=4.15,1.45
rect(cx0,cy0,cw,chh,"#EEF6E9",1.0,r=.08);txt("(c)  Nearest ×2, 3×3 conv, then concatenate",cx0+cw/2,cy0-.2,11.5)
yt,yb=cy0+1.08,cy0+.42
def bar(x,y,w,c,s,sub):rect(x,y-.17,w,.34,c,1.0);txt(s,x+w/2,y,11);txt(sub,x+w/2,y-.27,9.5)
bar(cx0+.15,yt,.75,PUR,"encoder","48×16×16")
bar(cx0+.15,yb,.75,ORANGE,"bottom","96×8×8")
rect(cx0+1.25,yb-.17,.92,.34,YEL,1.0);txt("Up ×2",cx0+1.71,yb+.075,9.5);txt("Conv 3×3",cx0+1.71,yb-.075,9.5);txt("48×16×16",cx0+1.71,yb-.27,9.5)
arr((cx0+.91,yb),(cx0+1.24,yb),lw=1.1)
px=cx0+2.5;circ(px,yt,.12,"C")
arr((cx0+.91,yt),(px-.13,yt),dash=True,lw=1.1);arr((cx0+2.18,yb),(px,yb),(px,yt-.13),lw=1.1)
hx=cx0+2.95
rect(hx,yt-.17,.5,.34,PUR,1.0);rect(hx+.5,yt-.17,.5,.34,YEL,1.0);txt("48",hx+.25,yt,11);txt("48",hx+.75,yt,11);txt("96×16×16",hx+.5,yt-.27,9.5)
arr((px+.13,yt),(hx-.01,yt),lw=1.1)
# ---------- matplotlib ----------
def mpl():
    f=plt.figure(figsize=(FW,FH));a=f.add_axes([0,0,1,1]);a.set_xlim(0,FW);a.set_ylim(0,FH);a.axis("off");T=[]
    Q=[]
    for p in P:  # matplotlib 会把箭头一起切成虚线，这里拆成虚线身子 + 实线箭头；PPT 里仍是一根完整的线
        if p[0]=="arr" and p[3] and p[4]:
            _,pts,lw,_d,_h,c=p;(x0,y0),(x1,y1)=pts[-2:];L=((x1-x0)**2+(y1-y0)**2)**.5;q=(x1-(x1-x0)*.13/L,y1-(y1-y0)*.13/L)
            Q+=[("arr",(*pts[:-1],q),lw,True,False,c),("arr",(q,pts[-1]),lw,False,True,c)]
        else:Q.append(p)
    for i,p in enumerate(Q):
        z=2+i*.01
        if p[0]=="rect":
            _,x,y,w,h,fc,lw,r,ec,dash,_z=p
            a.add_patch(FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f"round,pad={r}",fc=fc,ec=ec,lw=lw,zorder=z) if r else Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw,zorder=z))
        elif p[0]=="img":
            _,k,x,y,w,h,_z=p;a.imshow(IM[k],extent=(x,x+w,y,y+h),interpolation="nearest",aspect="auto",zorder=z);a.add_patch(Rectangle((x,y),w,h,fc="none",ec=INK,lw=.8,zorder=z+.001))
        elif p[0]=="arr":
            _,pts,lw,dash,head,c=p
            for j in range(len(pts)-1):
                last=j==len(pts)-2
                a.add_patch(FancyArrowPatch(pts[j],pts[j+1],arrowstyle="-|>,head_length=4.2,head_width=2" if last and head else "-",mutation_scale=1.35,lw=lw,ls=(0,(4,2.5)) if dash else "-",color=c,shrinkA=0,shrinkB=0,zorder=z,joinstyle="miter"))
        elif p[0]=="circ":a.add_patch(Ellipse(p[1:3],2*p[3],2*p[3],fc=p[4],ec=INK,lw=1.1,zorder=z))
        else:
            _,s,x,y,sz,ha,va,rot,it,b,c=p;T.append(a.text(x,y,s,fontsize=sz,ha=ha,va="center",rotation=rot,style="italic" if it else "normal",weight="bold" if b else "normal",color=c,zorder=z+5))
    a.set_xlim(0,FW);a.set_ylim(0,FH)
    f.canvas.draw();bb=[t.get_window_extent() for t in T]
    for i in range(len(bb)):
        if bb[i].x0<0 or bb[i].x1>f.bbox.x1 or bb[i].y0<0 or bb[i].y1>f.bbox.y1:print("出界",T[i].get_text())
        for j in range(i):
            if bb[i].overlaps(bb[j]):print("字压字",T[i].get_text(),"|",T[j].get_text())
        for p in P:
            if p[0]=="img":
                x0,y0,x1,y1=[v*f.dpi for v in(p[2],p[3],p[2]+p[4],p[3]+p[5])]
                if bb[i].x0<x1-2 and bb[i].x1>x0+2 and bb[i].y0<y1-2 and bb[i].y1>y0+2:print("字压图",T[i].get_text(),p[1])
    f.savefig(OUT+"/unet.png",dpi=300);f.savefig(OUT+"/unet.svg");f.savefig(OUT+"/unet.pdf")
def pptx():
    from pptx import Presentation
    from pptx.util import Inches as I,Pt
    from pptx.dml.color import RGBColor as C
    from pptx.enum.shapes import MSO_SHAPE as S
    from pptx.enum.text import PP_ALIGN as A,MSO_ANCHOR
    from pptx.oxml import parse_xml
    ns='xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    pr=Presentation();pr.slide_width=I(FW);pr.slide_height=I(FH);sh=pr.slides.add_slide(pr.slide_layouts[6]).shapes
    col=lambda h:C.from_string({"white":"FFFFFF"}.get(h,h.lstrip("#")).upper())
    def style(o,fc,ec,lw):
        o.shadow.inherit=False;o.line.color.rgb=col(ec);o.line.width=Pt(lw)
        if fc:o.fill.solid();o.fill.fore_color.rgb=col(fc)
    for p in P:
        if p[0]=="rect":
            _,x,y,w,h,fc,lw,r,ec,*_z=p;o=sh.add_shape(S.ROUNDED_RECTANGLE if r else S.RECTANGLE,I(x),I(FH-y-h),I(w),I(h))
            if r:o.adjustments[0]=r/min(w,h)
            style(o,fc,ec,lw)
        elif p[0]=="circ":
            _,x,y,r,fc=p;style(sh.add_shape(S.OVAL,I(x-r),I(FH-y-r),I(2*r),I(2*r)),fc,INK,1.1)
        elif p[0]=="img":
            _,k,x,y,w,h,_z=p;m=Image.fromarray(IM[k]);q=max(1,512//m.width);b=io.BytesIO();m.resize((m.width*q,m.height*q),0).save(b,"PNG");b.seek(0)
            o=sh.add_picture(b,I(x),I(FH-y-h),I(w),I(h));o.name=k;o.line.color.rgb=col(INK);o.line.width=Pt(.8)
        elif p[0]=="arr":
            _,pts,lw,dash,head,c=p
            for j in range(len(pts)-1):
                (x0,y0),(x1,y1)=pts[j:j+2];o=sh.add_connector(1,I(x0),I(FH-y0),I(x1),I(FH-y1));o.shadow.inherit=False;o.line.color.rgb=col(c);o.line.width=Pt(lw);ln=o.line._get_or_add_ln()
                if dash:ln.append(parse_xml(f'<a:prstDash {ns} val="dash"/>'))
                if head and j==len(pts)-2:ln.append(parse_xml(f'<a:tailEnd {ns} type="triangle" w="med" len="med"/>'))
        else:
            _,t,x,y,sz,ha,va,rot,it,b,c=p;w=max(.3,len(t)*sz*.0085+.1);h=sz/72*1.3
            x0=x-w/2 if ha=="center" or rot else x if ha=="left" else x-w
            o=sh.add_textbox(I(x0),I(FH-y-h/2),I(w),I(h));o.rotation=-rot;f=o.text_frame;f.word_wrap=False;f.margin_left=f.margin_right=f.margin_top=f.margin_bottom=0;f.vertical_anchor=MSO_ANCHOR.MIDDLE
            g=f.paragraphs[0];g.alignment={"center":A.CENTER,"left":A.LEFT,"right":A.RIGHT}[ha];u=g.add_run();u.text=t;u.font.size=Pt(sz);u.font.name="Times New Roman";u.font.italic=it;u.font.color.rgb=col(c)
    pr.core_properties.author=pr.core_properties.last_modified_by="";pr.save(OUT+"/unet.pptx")
    from collections import Counter;print(Counter(str(o.shape_type) for o in sh))
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True);mpl();pptx()
