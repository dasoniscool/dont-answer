"""Packs photographed CC0 surfaces (ambientCG) for the game and draws the wallpapers. Colour: rgb. Relief: normal x, normal y, roughness."""
import zipfile, io, sys, numpy as np, os; from PIL import Image, ImageDraw, ImageFilter; from multiprocessing import Pool
W = os.path.dirname(os.path.abspath(__file__)); Z = W+'/../../work/tex/zip/'; O = W+'/../../public/world/'; os.makedirs(O, exist_ok=True)
def save(n, c, nr, q=88): Image.fromarray(np.clip(c,0,255).astype('u1')).save(O+n+'_c.webp', quality=q, method=5); Image.fromarray(np.clip(nr,0,255).astype('u1')).save(O+n+'_n.webp', quality=92, method=5)
def photo(a):
    n, src = a; z = zipfile.ZipFile(Z+src+'.zip'); g = lambda k: next((np.array(Image.open(io.BytesIO(z.read(f))).convert('RGB' if k != 'Roughness' else 'L')) for f in z.namelist() if f.endswith(f'_{k}.jpg') and '/' not in f and '..' not in f), None)
    c, nn, r = g('Color'), g('NormalGL'), g('Roughness'); r = np.full(c.shape[:2], 200, 'u1') if r is None else r; save(n, c, np.dstack([nn[...,0], nn[...,1], r])); return n+' '+'x'.join(map(str, c.shape))+' mean '+str(c.mean((0,1)).round())
S = 2048; T = 2.12  # four rolls of .53 m
def leaf(d, x, y, a, l, w, f):
    t = np.linspace(0,1,9); s = np.sin(t*np.pi)**.8*w; c, q = np.cos(a), np.sin(a); up = [(x+c*l*u-q*v, y+q*l*u+c*v) for u, v in zip(t, s)]; dn = [(x+c*l*u+q*v, y+q*l*u-c*v) for u, v in zip(t, s)]; pts = up+dn[::-1]
    for ox in (-S*2,0,S*2):
        for oy in (-S*2,0,S*2):
            if -S < x+ox < S*3 and -S < y+oy < S*3: d.polygon([(px+ox,py+oy) for px, py in pts], fill=f)
def dot(d, x, y, r, f):
    for ox in (-S*2,0,S*2):
        for oy in (-S*2,0,S*2): d.ellipse([x+ox-r,y+oy-r,x+ox+r,y+oy+r], fill=f)
def curve(d, pts, w, f):
    for ox in (-S*2,0,S*2):
        for oy in (-S*2,0,S*2): d.line([(x+ox,y+oy) for x, y in pts], fill=f, width=w, joint='curve')
def tile_noise(n, seed, amp=1.8):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n)*n; k = np.hypot(*np.meshgrid(f, f)); k[0,0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*k**-amp).real; a -= a.mean(); return (a/a.std()).astype('f4')
def paper(n):
    M = S*2; r = np.random.default_rng(3); L = [Image.new('L', (M,M), 0) for _ in range(3)]; D = [ImageDraw.Draw(i) for i in L]; roll = M//4   # drawn at double size, then shrunk
    if n == 'arrows':     # striped, with stacked arrow marks climbing every other stripe
        for i in range(16):
            x = i*M/16
            if i % 2 == 0: D[0].rectangle([x, 0, x+M/16-1, M], fill=150)
            D[1].rectangle([x-3, 0, x+3, M], fill=110)
            if i % 2 == 0:
                for j in range(8):
                    cx, cy = x+M/32, j*M/8+(i//2 % 2)*M/16+40; w, h = 66, 52
                    for k in range(2): y = cy+k*62; D[1].polygon([(cx,y),(cx+w,y+h),(cx+w,y+h+34),(cx,y+36),(cx-w,y+h+34),(cx-w,y+h)], fill=205-k*55)
                    D[1].rectangle([cx-9, cy+110, cx+9, cy+158], fill=120)
        base, tone, ink, acc = (170,150,84), (150,131,70), (92,78,38), (120,96,44)
    elif n == 'medallion':  # ovals wreathed in leaves with a posy inside, vines between
        for i in range(8):
            for j in range(4):
                cx, cy = (i+.5)*M/8, (j+(.5 if i % 2 else 0))*M/4+M/16; a, b = 128, 212
                for k in range(46): t = k/46*2*np.pi; x, y = cx+np.cos(t)*a, cy+np.sin(t)*b; leaf(D[1], x, y, t+np.pi/2+.55*(1 if k % 2 else -1), 38, 8.5, 215)
                for k in range(30): t = k/30*2*np.pi; dot(D[1], cx+np.cos(t)*(a-26), cy+np.sin(t)*(b-28), 4.5, 170)
                curve(D[1], [(cx+np.sin(v*5)*10, cy+100-v*150) for v in np.linspace(0,1,20)], 6, 200)
                for k in range(9): v = k/9; leaf(D[1], cx+np.sin(v*5)*10, cy+90-v*120, -np.pi/2+(1 if k % 2 else -1)*1.0, 44, 11, 190)
                for dx, dy, q in ((0,-62,30),(-34,-24,24),(36,-30,24),(4,6,22)):
                    for k in range(7): t = k/7*2*np.pi+dx; leaf(D[2], cx+dx, cy+dy, t, q, q*.33, 215)
                    dot(D[1], cx+dx, cy+dy, 6, 235)
                for s in (1,-1):
                    curve(D[1], [(cx+s*(18+26*np.sin(v*6)), cy+b+18+v*150) for v in np.linspace(0,1,24)], 5, 150)
                    for k in range(6): v = k/6; leaf(D[1], cx+s*(18+26*np.sin(v*6)), cy+b+18+v*150, np.pi/2-s*(.9 if k % 2 else -.7), 34, 8, 170)
        base, tone, ink, acc = (188,170,128), (176,157,114), (62,58,60), (104,62,54)
    elif n == 'damask':  # hotel red, dark flames
        for i in range(8):
            for j in range(4):
                cx, cy = (i+.5)*M/8, (j+(.5 if i % 2 else 0))*M/4+M/8
                for s in (1,-1):
                    for k, (l, w, a0, y0) in enumerate(((250,54,1.35,170),(210,44,1.0,150),(170,38,.62,120),(130,30,.22,90),(110,26,-.35,70),(90,22,-.85,50))): leaf(D[0], cx, cy+y0, -np.pi/2-s*(1.57-a0), l, w, 220); leaf(D[1], cx, cy+y0, -np.pi/2-s*(1.57-a0), l*.80, w*.36, 200)
                    curve(D[1], [(cx+s*(20+120*np.sin(v*np.pi)), cy-230+v*470) for v in np.linspace(0,1,30)], 7, 170)
                    for k in range(5): v = .15+k*.17; dot(D[1], cx+s*(20+120*np.sin(v*np.pi)), cy-230+v*470, 11, 210)
                leaf(D[0], cx, cy+190, -np.pi/2, 430, 48, 235); leaf(D[1], cx, cy+150, -np.pi/2, 330, 16, 210)
        base, tone, ink, acc = (104,24,22), (74,13,14), (132,72,40), (60,10,10)
    else:  # sprig: sick green, pinstripes and tiny flowers
        for i in range(32): D[1].rectangle([i*M/32-2, 0, i*M/32+2, M], fill=120 if i % 4 else 200); D[0].rectangle([i*M/32, 0, i*M/32+M/64, M], fill=70)
        for i in range(8):
            for j in range(16):
                cx, cy = (i+.5)*M/8, (j+(.5 if i % 2 else 0))*M/16+M/32; a = -np.pi/2+r.normal(0,.12); curve(D[1], [(cx+np.cos(a)*v*90, cy+44+np.sin(a)*v*90) for v in (0,.5,1)], 5, 190)
                for k in range(4): leaf(D[1], cx+np.cos(a)*(k*20), cy+44+np.sin(a)*k*20, a+(1 if k % 2 else -1)*.95, 40, 9, 190)
                for k in range(5): leaf(D[2], cx+np.cos(a)*92, cy+44+np.sin(a)*92, k/5*2*np.pi, 21, 7.5, 220)
        base, tone, ink, acc = (128,136,96), (118,125,86), (66,76,46), (138,104,84)
    A = [np.array(i.resize((S,S), Image.LANCZOS)).astype('f4')/255 for i in L]; blot, fine, mid = tile_noise(S, 1), tile_noise(S, 2, .35), tile_noise(S, 3, 1.1)
    ware = np.clip(1.02+.16*mid+.10*blot, .35, 1); c = np.array(base, 'f4')[None,None]*np.ones((S,S,1), 'f4')
    for a, col, o in ((A[0],tone,.95),(A[1],ink,.82),(A[2],acc,.80)): k = (a*o*np.clip(ware+.05*fine, 0, 1))[...,None]; c = c*(1-k)+np.array(col,'f4')*k
    x = (np.arange(S)+.5)/S*4; e = np.abs(x-np.round(x))*.53; seam = np.exp(-(e/.0011)**2)[None]; lap = np.exp(-(e/.010)**2)[None]; c *= (1+.022*fine+.045*blot+.03*mid)[...,None]; c *= (1-.55*seam-.07*lap)[...,None]; per = np.array([1,.955,1.02,.975])[(x.astype(int))%4][None,:,None]; c *= per
    h = (A[1]*.35+A[2]*.35+A[0]*.22)*(.9 if n != 'arrows' else .5) + .10*fine + .16*mid - 1.3*seam + .22*lap; h = np.array(Image.fromarray(h).filter(ImageFilter.GaussianBlur(.7))) if False else h; gx, gy = np.roll(h,-1,1)-np.roll(h,1,1), np.roll(h,-1,0)-np.roll(h,1,0); s = .42; l = 1/np.sqrt((gx*s)**2+(gy*s)**2+1)
    ro = .80-.10*A[0]-.13*A[1]+.05*mid*.5; save('paper_'+n, c, np.dstack([(-gx*s*l*.5+.5)*255, (gy*s*l*.5+.5)*255, ro*255]), 90); return 'paper_'+n
P = dict(plaster='Plaster002', decay='PaintedPlaster014', brick='PaintedBricks004', concrete='Concrete031', slab='Concrete036', tile='Tiles133A', carpet='Carpet016', felt='Carpet012', redcarpet='Carpet013', ceiling='OfficeCeiling001', rust='Rust009', trim='PaintedWood009C', darkwood='PaintedWood005', metal='Metal041B', mould='Wallpaper002C', stud='Wood080')
if __name__ == '__main__':
    with Pool(8) as p:
        a, b = p.map_async(photo, P.items()), p.map_async(paper, ['arrows','medallion','damask','sprig']); print('\n'.join(a.get()+b.get()))
    I = [Image.open(O+f'paper_{n}_c.webp').resize((700,700)) for n in ('arrows','medallion','damask','sprig')]; s = Image.new('RGB',(2800,700)); [s.paste(i,(k*700,0)) for k, i in enumerate(I)]; s.save(W+'/../../work/look/papers.jpg')
    print(round(sum(os.path.getsize(O+f) for f in os.listdir(O))/1e6,1),'MB')
