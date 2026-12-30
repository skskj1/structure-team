"""用 Ansys ACP 模型的模態結果畫圖 8、圖 9。◆CC 2026-12-30。數值換算成尾翼最大位移 1 mm。分析值，未實測。"""
import re,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
import matplotlib; matplotlib.use('Agg'); import matplotlib.tri as mt
from matplotlib.colors import ListedColormap
W=sys.argv[1]; K='C:/Windows/Fonts/kaiu.ttf'; R='C:/Windows/Fonts/times.ttf'
def load(m):
    L=open(f'{W}/m{m}.csv').read().split('\n'); f=float(L[0]); a=np.array([[float(x) for x in l.split(',')] for l in L[1:] if l.strip()]); a=a[a[:,0]>0]; x,y,u,ex,ey,g=a[:,1]*1e3,a[:,2]*1e3,a[:,3],a[:,4],a[:,5],a[:,6]
    k=(y<115.01); s=abs(u).max(); return f,x[k],y[k],u[k]/s,ex[k]/s*1e-3*1e6,ey[k]/s*1e-3*1e6,g[k]/s*1e-3*1e6
def text(d,x,y,s,z,mid=False):
    p=re.findall(r'[\x20-\x7e×−]+|[^\x20-\x7e×−]+',s); f=[ImageFont.truetype(R if re.match(r'[\x20-\x7e×−]',q) else K,z) for q in p]
    if mid: x-=sum(g.getlength(q) for g,q in zip(f,p))/2
    for g,q in zip(f,p): d.text((x,y),q,font=g,fill='black',anchor='ls'); x+=g.getlength(q)
COL=[tuple(int(a*.68) for a in c) for c in [(0,0,255),(0,179,255),(0,255,255),(0,255,179),(0,255,0),(179,255,0),(255,255,0),(255,179,0),(255,0,0)]]
sc=7.225; X,Y=400,150; H=115*sc; P=lambda x,y:(X+x*sc,Y+H-y*sc)
def panel(m,kind,title,D):
    f,x,y,u,ex,ey,g=D; v=abs(u) if kind=='def' else ey; T=mt.Triangulation(x,y); I=mt.LinearTriInterpolator(T,v); lo,hi=v.min(),v.max()
    o=Image.new('RGB',(1900,1130),'white'); w,h=int(200*sc)+1,int(H)+1; gx,gy=np.meshgrid(np.arange(w)/sc,(h-1-np.arange(h))/sc); z=I(gx,gy); q=np.clip(((z-lo)/(hi-lo)*9).filled(0).astype(int),0,8); im=Image.fromarray(np.array(COL,np.uint8)[q])
    M=Image.new('L',o.size,0); poly=[P(0,0),P(200,0),P(160,115),P(90,115)]; ImageDraw.Draw(M).polygon(poly,fill=255); B=Image.new('RGB',o.size,'white'); B.paste(im,(X,Y)); o.paste(B,(0,0),M); d=ImageDraw.Draw(o); d.line(poly+[poly[0]],fill='black',width=4)
    text(d,40,80,title,58)
    if kind=='def': text(d,40,190,'位移 (mm)',44)
    else:
        text(d,40,190,'應變 (×10',44); F=ImageFont.truetype(R,44); G=ImageFont.truetype(R,30); a=40+ImageFont.truetype(K,44).getlength('應變')+F.getlength(' (×10'); d.text((a,172),'−6',font=G,fill='black',anchor='ls'); d.text((a+G.getlength('−6'),190),')',font=F,fill='black',anchor='ls')
    for i,c in enumerate(COL[::-1]): d.rectangle((40,220+i*52,95,272+i*52),fill=c,outline='black',width=2)
    for i in range(10): a=hi-(hi-lo)*i/9; text(d,110,234+i*52,(f'{a:.2f}' if kind=='def' else f'{a:.0f}').replace('-','−'),38)
    a,b=P(0,0),P(50,0); yb=Y+H+50; d.line((a[0],yb,b[0],yb),fill='black',width=8); text(d,(a[0]+b[0])/2,yb+48,'50 mm',38,True); text(d,X+100*sc,Y+H+60,'翼根（固定端）',44,True); text(d,X+125*sc,Y-18,'翼尖',44,True); text(d,X+34*sc,Y+H-70*sc,'前緣',44,True); text(d,X+189*sc,Y+H-70*sc,'後緣',44,True)
    if kind=='str':
        for L,c,(ox,oy) in (('A',(120,20),(-66,16)),('B',(120,30),(-66,10)),('C',(140,20),(30,16))):
            c=P(*c); d.ellipse((c[0]-15,c[1]-15,c[0]+15,c[1]+15),fill='white',outline='black',width=6); d.text((c[0]+ox,c[1]+oy),L,font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',56),fill='black',stroke_width=5,stroke_fill='white',anchor='ls')
    return o
def sheet(a,b,n): o=Image.new('RGB',(3800,1130),'white'); o.paste(a,(0,0)); o.paste(b,(1900,0)); o.resize((2660,791),Image.LANCZOS).save(n)
D={m:load(m) for m in (1,2,3)}
for m,D0 in D.items():
    f,x,y,u,ex,ey,g=D0; T=mt.Triangulation(x,y); at=lambda v,p:float(mt.LinearTriInterpolator(T,v)(*p))
    print(m,'%.1f Hz'%f,{n:(round(at(ey,p)),round(at((ex+ey+g)/2,p)),round(at((ex+ey-g)/2,p))) for n,p in (('A',(120,20)),('B',(120,30)),('C',(140,20)),('尖',(120,105)))},'應變範圍',ey.min().round(),ey.max().round())
for m,(px,py),sg in ((1,(120,20),1),(2,(60,10),1)):
    d=D[m]; T=mt.Triangulation(d[1],d[2]); 
    if float(mt.LinearTriInterpolator(T,d[5])(px,py))*sg<0: D[m]=(d[0],d[1],d[2],-d[3],-d[4],-d[5],-d[6])
sheet(panel(1,'def','(a) 一階彎曲',D[1]),panel(2,'def','(b) 一階扭轉',D[2]),'圖8_尾翼變形_ACP.png'); sheet(panel(1,'str','(a) 一階彎曲',D[1]),panel(2,'str','(b) 一階扭轉',D[2]),'圖9_尾翼應變_ACP.png')
