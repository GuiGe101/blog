"""一弧山水 • 24fps. Run with Python 3.12 on Windows."""
import sys, os, subprocess as sp, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'_deps'))
import numpy as np, moderngl as gl, imageio_ffmpeg
from PIL import Image,ImageFont,ImageDraw,ImageFilter
Path('review').mkdir(exist_ok=True)
Path('cache').mkdir(exist_ok=True)
fps=24
# edit decision list: start, material, poem card
cuts=[
    (0,'horizon',0),(36,'magma',1),(54,'contour',1),(69,'crater',1),
    (108,'boil',2),(126,'bubble',2),(138,'jade',2),(150,'steam',2),
    (186,'marsh',0),(210,'rain',0),(222,'parasol',3),(240,'porcelain',3),
    (252,'tile',3),(270,'bridge',3),(312,'lacquer',0),(328,'fan',0),
    (340,'vein',0),(352,'wood',0),(365,'gold',4),(382,'village',4),
    (432,'parasol',0),(440,'jade',0),(448,'contour',0),(456,'magma',0),
    (464,'horizon',0),(472,'dawn',5),(576,'end',0)]
cards=['','火山沉睡','热海醒来','雨落和顺','秋满江东','腾冲']
def typeset(card):
    # 1:2 texture. Render the small caps optically, spacing the glyphs independently.
    mask=Image.new('RGBA',(2400,1200))
    d=ImageDraw.Draw(mask)
    def typeface(text,y,sz,name,advance,x=1200,col='white'):
        ft=ImageFont.truetype('C:/Windows/Fonts/'+name,sz)
        for i,ch in enumerate(text):
            l,t,r,b=ft.getbbox(ch)
            d.text((x+(i-(len(text)-1)*.5)*advance-(l+r)/2,y-(b+t)/2),ch,font=ft,fill=col)
    if card==5:
        typeface(cards[5],512,450,'simhei.ttf',455,1150)
        typeface('TENGCHONG',859,67,'GARA.TTF',96,1182)
        typeface('火山 · 热海 · 和顺',974,63,'STLITI.TTF',84,1182,col='#7b7468')
        d.rounded_rectangle((1660,351,1750,515),radius=10,fill='#be4125')
        for j,ch in enumerate('云南'): typeface(ch,395+75*j,72,'STLITI.TTF',80,1704)
    elif card:
        typeface(cards[card],600,242,'STZHONGS.TTF',323)
    return mask

def setup(w):
    global ctx,frame,vao,program,W,H,texcache
    W,H=w,w*9//16
    ctx=gl.create_standalone_context()
    print(ctx.info['GL_RENDERER'],W,H,flush=True)
    frame=ctx.simple_framebuffer((W,H),components=3)
    frame.use()
    prog=ctx.program(vertex_shader='''#version 330
    out vec2 st;
    void main(){st=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(st*2.-1.,0,1);}
    ''',fragment_shader='\n'.join(Path(f+'.glsl').read_text('utf8') for f in ['base','material','land','marsh','main']))
    program=prog
    vao=ctx.vertex_array(prog,[])
    texcache={}
    rng=np.random.default_rng(38)
    def register(name,im,rep=False):
        tex=ctx.texture(im.size,len(im.getbands()),im.tobytes())
        tex.repeat_x=tex.repeat_y=rep
        tex.build_mipmaps()
        tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        texcache[name]=tex
    register('noise',Image.fromarray(rng.integers(0,256,(1024,1024,4),dtype=np.uint8)),True)
    for index in range(6):register(index,typeset(index))
    register('blank',Image.new('RGBA',(8,8)))
    for p in Path('cache').glob('*.png'):
        with Image.open(p) as im: register(p.stem,im.convert('RGBA'))
    for i,uni in enumerate(['randoms','words','back','mid','front','hero']):
        if uni in prog:prog[uni].value=i
    if 'height' in prog:prog['height'].value=float(H)

def shot(f):
    n=max(i for i,c in enumerate(cuts) if c[0]<=f)
    a,name,card=cuts[n]
    return n,a,name,card,cuts[n+1][0]

def draw(f,clean=False):
    i,start,name,card,end=shot(f)
    u=(f-start)/(end-start)
    fade=1. if i>0 and cuts[i-1][2]==card else max(0.,min(1.,u/.14))
    for key,value in dict(shot=i,t=f/fps,u=u,caption=0 if clean else card,captionFade=0. if clean else fade).items():
        if key in program:program[key].value=value
    textures={'crater':['blank','blank','blank','balloon'],'marsh':['blank','blank','blank','boat'],'rain':['blank','blank','blank','blank'],'bridge':['bridge0','bridge1','bridge2','walker'],'village':['village0','village1','village2','blank']}
    for j,key in enumerate(['noise',card,'blank','blank','blank','blank']):texcache.get(key,texcache['blank']).use(j)
    for j,key in enumerate(textures.get(name,['blank']*4),start=2):texcache.get(key,texcache['blank']).use(j)
    vao.render(gl.TRIANGLES,vertices=3)
    return frame.read(components=3,alignment=1)

def still(f,clean=False):return Image.frombytes('RGB',(W,H),draw(f,clean))
def grid(numbers,path='review/grid.jpg'):
    out=Image.new('RGB',(3*480,((len(numbers)+2)//3)*272))
    for j,f in enumerate(numbers):
        im=still(f).resize((480,270),Image.Resampling.LANCZOS)
        out.paste(im,(480*(j%3),272*(j//3)))
    out.save(path,quality=94)

def encode(target):
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','24','-i','-','-i','cache/score.wav','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','10','-preset','fast','-crf','16','-c:a','aac','-b:a','320k','-movflags','+faststart','-metadata','title=腾冲 · 一弧山水',target]
    tic=time.perf_counter()
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    for f in range(576):
        proc.stdin.write(draw(f))
        if f%48==0: print(f,round(time.perf_counter()-tic,2),flush=True)
    proc.stdin.close()
    if proc.wait():raise RuntimeError('encode failed')
if __name__=='__main__':
    setup(int(sys.argv[1]))
    task=sys.argv[2]
    if task=='grid':
        grid([int(f) for f in sys.argv[3:]] or [(a[0]+b[0])//2 for a,b in zip(cuts,cuts[1:])])
    elif task=='still':
        for f in map(int,sys.argv[3:]):still(f).save(f'review/{f}.png')
    else:encode(task)
