import sys,os,numpy as np,cv2 as cv,math,json,subprocess as sp
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from math import sin,cos,pi
cv.setNumThreads(2)
W,H=1080,1920
white='#fcfcfe';acc='#43e3d1';teal='#079187';pale='#abfff1';gray='#acb1b8';slate='#292c30';dark='#101113';aqua='#2db7ae'
def cl(x):return min(1,max(0,x))
def e(n,start,dur=10):
 t=cl((n-start)/dur)
 return 1-(1-t)**3
def ramp(n,start,dur=10):
 t=cl((n-start)/dur);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
@lru_cache(None)
def font(sz,sty):
 if sty=='i':return ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',sz,index=2)
 f=ImageFont.truetype('/System/Library/Fonts/SFNS.ttf',sz)
 f.set_variation_by_axes([100,48,400,{'b':775,'r':525,'h':875}[sty]])
 return f
@lru_cache(1400)
def label(txt,sz,col=white,sty='b'):
 f=font(sz,sty); l,t,r,b=f.getbbox(txt)
 I=Image.new('RGBA',(r-l+8,b-t+8));ImageDraw.Draw(I).text((4-l,4-t),txt,font=f,fill=col,stroke_width=1 if sty=='i' else 0)
 if sty=='i':I=I.resize((int(I.width*.88),I.height),Image.Resampling.LANCZOS)
 return I
def put(im,ob,x,y,align='c'):
 x=round(x-({'l':0,'c':.5,'r':1}[align])*ob.width);y=round(y-ob.height/2)
 im.paste(ob,(x,y),ob if ob.mode=='RGBA' else None)
def txt(im,t,x,y,s,col=white,sty='b',align='c',width=None):
 o=label(t,s,col,sty)
 if width and o.width>width:o=o.resize((width,round(o.height*width/o.width)),Image.Resampling.LANCZOS)
 put(im,o,x,y,align)
def box(d,x,y,w,h,fill=dark,stroke=None,r=15,lw=2):
 d.rounded_rectangle((round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2)),r,fill,stroke,lw)
def disk(d,x,y,r,c,st=None,lw=2):d.ellipse((x-r,y-r,x+r,y+r),c,st,lw)
def tick(d,x,y,c=acc,k=1):
 d.line([(x-15*k,y),(x-4*k,y+11*k),(x+16*k,y-12*k)],c,max(2,int(6*k)),joint='curve')
def drawline(d,xy,c,w=3):d.line([tuple(map(int,p)) for p in xy],c,w,joint='curve')
def head(im,n,start,left,ital,sub):
 a=label(left,60,white,'h');b=label(ital,62,white,'i') if ital else None
 w=a.width+(b.width+9 if b else 0)
 h=Image.new('RGBA',(w,92));put(h,a,0,46,'l')
 if b:put(h,b,a.width+9,46,'l')
 if w>955:h=h.resize((955,round(92*955/w)),Image.Resampling.LANCZOS)
 v=1-e(n,start,10); y=128+24*v
 put(im,h,540,y)
 z=label(sub,59,white,'b')
 k=e(n,start-1,12) if start else 1
 if z.width>932: z=z.resize((932,round(z.height*932/z.width)))
 w=z.width+34
 tile=Image.new('RGB',(w,68),'#08786F');put(tile,z,w/2,34)
 if k>0:im.paste(tile.crop((0,0,max(1,int((1 if n==0 else k)*w)),68)),(int(540-w/2),169))
def tag(im,t,x,y,size=44):
 obj=label(t,size);u=obj.width+65
 box(ImageDraw.Draw(im),x,y,u,size+42,'#1d1e21','#484a4f',9)
 im.paste(aqua,(int(x-u/2),int(y-size/2-21),int(x-u/2+13),int(y+size/2+21)))
 put(im,obj,x+6,y)
def imageat(im,src,x,y,w,h,r=18,border='#878b91'):
 src=cv.resize(src,(int(w),int(h)),interpolation=cv.INTER_AREA if w<src.shape[1] else cv.INTER_CUBIC)
 pic=Image.fromarray(cv.cvtColor(src,cv.COLOR_BGR2RGB));mask=maskof(w,h,r)
 im.paste(pic,(round(x-w/2),round(y-h/2)),mask)
 if border:box(ImageDraw.Draw(im),x,y,w,h,None,border,r,2)
@lru_cache(120)
def maskof(w,h,r):
 m=Image.new('L',(w,h));ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,255);return m
def makebg():
 yy,xx=np.mgrid[:H,:W]
 z=(7+5*np.exp(-((xx-540)**2+(yy-700)**2)/230000)).astype('uint8')
 im=Image.fromarray(np.stack([z,z,z+1],2));d=ImageDraw.Draw(im)
 for x in range(0,W,36):
  for y in range(12,1420,36):
   v=int(18+20*(1-abs(x-540)/800));disk(d,x,y,1.6,(v,v,v+1))
 return im
bg=makebg()
def halo(im):
 # Diffuse light from the illustration only.
 p=np.array(im.crop((0,264,1080,1200)))
 b=cv.resize(p,(135,117),interpolation=cv.INTER_AREA)
 g=cv.GaussianBlur(b,(0,0),4)
 p=cv.addWeighted(p,1,cv.resize(g,(1080,936)),.26,-2)
 im.paste(Image.fromarray(p),(0,264))
def cable(im,n,k):
 d=ImageDraw.Draw(im)
 x0,y0=540,682
 def P(t):
  x=330*(2*t-1);y=0
  f=math.sin(pi*t)
  ang=2*pi*t*5+.028*n
  return (x0+x*(1-.72*k)+k*(240*math.sin(ang)+85*math.sin(ang*2.2))*f,y0+k*(208*math.cos(ang*.65)+82*math.sin(ang*2.4))*f+9*math.sin(t*8+n*.08))
 pts=[P(j/480) for j in range(481)]
 for i in range(0,480,6):
  c=(int(30+30*i/480),int(125+110*i/480),int(123+100*i/480))
  drawline(d,pts[i:i+7],'#0a2321',17);drawline(d,pts[i:i+7],c,9)
 disk(d,*pts[0],16,dark,white,4);disk(d,*pts[-1],17,white)
 q=int(480*((n%42)/42));drawline(d,pts[q:q+11],white,10)
from pathlib import Path
import argparse,bisect,tempfile

def sizefit(img,w,h):
    z=min(w/img.shape[1],h/img.shape[0])
    return max(1,round(img.shape[1]*z)),max(1,round(img.shape[0]*z))

class Insert:
    def __init__(self,p):
        self.im=None
        self.v=None
        if p.suffix.lower() in ['.mp4','.mov','.mkv','.m4v','.webm']:
            self.v=cv.VideoCapture(str(p))
            self.fps=self.v.get(5)
            self.last=-1
            if not self.v.isOpened() or not self.fps:raise ValueError(p)
        else:
            self.im=cv.imread(str(p))
            if self.im is None:raise ValueError(p)
    def at(self,t):
        if self.v:
            k=round(t*self.fps)
            if k!=self.last:
                if k!=self.last+1:self.v.set(1,k)
                ok,a=self.v.read()
                if ok:self.im=a
                else:raise ValueError(f'El apoyo no llega al segundo {t:.2f}')
                self.last=k
        return self.im

def diagram(im,b,n,span,asset):
    d=ImageDraw.Draw(im)
    head(im,n,0,*b['title'])
    k=b['kind'];rows=b.get('items',[])
    t=n/max(1,span-1)
    if k=='media':
        a=asset.at(n/30+b.get('offset',0))
        w,h=sizefit(a,918,755)
        w,h=round(w*(.93+.07*t)),round(h*(.93+.07*t))
        y=675+round(55*(1-e(n,0,12)))
        box(d,540,y,w+22,h+22,'#111214','#858b8b',31)
        imageat(im,a,540,y,w,h,23)
    elif k=='knot':
        v=ramp(t,0,.88)
        cable(im,n,1-v if b.get('resolve',True) else v)
    elif k=='compare':
        for j,(name,lines) in enumerate(rows):
            x=316+j*448
            y=674+round(85*(1-e(n,j*4,13)))
            box(d,x,y,414,618,dark,aqua if j else gray,23,3)
            txt(im,name,x,y-223,54,acc if j else white,'i',width=366)
            for i,line in enumerate(lines):
                z=e(n,(i+.24*j)*span*.65/len(lines),12)
                if not z:continue
                cy=y-92+143*i+int(22*(1-z))
                box(d,x,cy,367,108,'#202426',None,13)
                txt(im,line,x,cy,38,white,'b',width=334)
    elif k in ('list','flow'):
        count=len(rows)
        inc=min(201,675/count)
        for j,line in enumerate(rows):
            v=e(n,span*.67*j/count-5,14)
            if not v:continue
            cy=int(680+(j-(count-1)/2)*inc+32*(1-v))
            if j and k=='flow':
                drawline(d,[(540,cy-inc+51),(540,cy-50)],acc,3)
            box(d,540,cy,802,106,dark,'#465451',15)
            if k=='flow':
                disk(d,205,cy,24,'#154542')
                txt(im,str(j+1),205,cy,30,pale)
            else:
                box(d,205,cy,40,40,None,aqua,7,3)
                if v>.96:tick(d,205,cy,acc,.8)
            txt(im,line,258,cy,45,white,'b','l',width=640)
    elif k=='cta':
        box(d,540,687,830,426,dark,aqua,28,3)
        txt(im,b['handle'],540,621,73,white,'b',width=750)
        txt(im,b['cta'],540,757,61,acc,'i',width=745)
        v=ramp(t,0,.76)
        box(d,205+335*v,835,max(2,670*v),9,acc,None,4)
    if b.get('tag'):
        if label(b['tag'],41).width>909:raise ValueError('Abreviá la etiqueta')
        tag(im,b['tag'],540,1118,41)
    halo(im)

def camera_card(im,a,band):
    y,z=band
    crop=a[y:z]
    w,h=sizefit(crop,936,519)
    v=cv.resize(crop,(w,h),interpolation=cv.INTER_AREA)
    fill=cv.resize(cv.GaussianBlur(cv.resize(v,(36,20)),(11,11),3),(936,519))
    fill=(fill*.64).astype('uint8')
    l=(936-w)//2;top=(519-h)//2
    fill[top:top+h,l:l+w]=v
    im.paste(Image.fromarray(cv.cvtColor(fill,cv.COLOR_BGR2RGB)),(72,1401),maskof(936,563,39).crop((0,0,936,519)))

def main():
    ap=argparse.ArgumentParser()
    for arg in ('video','plan','output'):ap.add_argument(arg,type=Path)
    args=ap.parse_args()
    plan=json.loads(args.plan.read_text())
    beats=plan['beats'];words=plan.get('words',[])
    if isinstance(words,str):words=json.loads((args.plan.parent/words).read_text())
    frame=lambda s:round(30*float(s))
    starts=[frame(b['start']) for b in beats]
    temporal=[frame(w['start']) for w in words]
    if starts!=sorted(set(starts)) or starts[0]!=0 or temporal!=sorted(temporal):
        raise ValueError('Revisá el orden de los tiempos. Primer bloque en cero.')
    if args.output.exists():raise FileExistsError(args.output)
    for b in beats:
        k=b['kind']
        if k not in ['face','list','flow','compare','knot','media','cta']:raise ValueError(k)
        if k!='face' and len(b['title'])!=3:raise ValueError('Se requieren tres partes del título')
        if k in ['list','flow'] and not 1<=len(b['items'])<=5:raise ValueError('Usá de 1 a 5 filas')
        if k=='compare' and (len(b['items'])!=2 or any(not 1<=len(q[1])<=3 for q in b['items'])):raise ValueError('Dos columnas, hasta tres filas')
        y,z=b.get('band',plan.get('band',[300,950]))
        if not 0<=y<z<=1920:raise ValueError('Recorte fuera de cuadro')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    cap=cv.VideoCapture(str(args.video))
    if not cap.isOpened() or abs(cap.get(5)-30)>.005:raise ValueError('Normalizá a 30 fps')
    count=int(cap.get(7))
    if starts[-1]>=count:raise ValueError('El último bloque queda fuera del video')
    starts.append(count)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        path=Path(tmp)/'visual.mp4'
        cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','15',str(path)]
        writer=sp.Popen(cmd,stdin=sp.PIPE)
        try:
            for n in range(count):
                ok,a=cap.read()
                if not ok or a.shape!=(H,W,3):raise ValueError(f'Falta el cuadro {n} o el tamaño no es 1080 × 1920')
                i=bisect.bisect_right(starts,n)-1
                b=beats[i];face=b['kind']=='face'
                if n==starts[i]:
                    insert=Insert(args.plan.parent/b['src']) if b['kind']=='media' else None
                if not face:
                    im=bg.copy()
                    diagram(im,b,n-starts[i],starts[i+1]-starts[i],insert)
                    camera_card(im,a,b.get('band',plan.get('band',[300,950])))
                j=bisect.bisect_right(temporal,n)-1
                sub=b.get('captions',not (face and plan.get('embedded',False)))
                if sub and j>=0 and n<frame(words[j]['end']):
                    w=words[j];italic=w.get('emphasis')
                    if face:
                        im=Image.fromarray(cv.cvtColor(a,cv.COLOR_BGR2RGB))
                        f=ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',100,index=1)
                        ImageDraw.Draw(im).text((540,1285),w['text'],fill='white',stroke_width=1,stroke_fill='black',font=f,anchor='mm')
                    else:txt(im,w['text'],540,1285,64 if italic else 52,white,'i' if italic else 'h',width=910)
                if not face or (sub and j>=0 and n<frame(words[j]['end'])):a=cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
                writer.stdin.write(a.tobytes())
        finally:
            cap.release();writer.stdin.close();status=writer.wait()
        if status:raise RuntimeError('Error de codificación')
        audio=args.plan.parent/plan['mix'] if plan.get('mix') else args.video
        sp.run(['ffmpeg','-v','error','-n','-i',str(path),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','48000','-b:a','224k','-t',str(count/30),'-movflags','+faststart',str(args.output)],check=True)
        print(args.output,count,'cuadros')
if __name__=='__main__':main()
