"""Build a customer card folder in the kad repo from a borang JSON.
usage: python3 bina.py butiran.json [qr.png] [monogram.png]
"""
import json,sys,os,shutil,asyncio,base64,io,html
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE='https://khairiazali-stack.github.io/kad/'
HARI=['Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu','Ahad'];BULAN=['Januari','Februari','Mac','April','Mei','Jun','Julai','Ogos','September','Oktober','November','Disember']
def main():
  k=json.load(open(sys.argv[1]));qr=sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else None;mono=sys.argv[3] if len(sys.argv)>3 else None
  tema=k.get('tema','pintu');slug=k['slug'];out=f'{REPO}/{slug}';src=f'{REPO}/tema/{tema}'
  if os.path.exists(out):shutil.rmtree(out)
  shutil.copytree(src,out,ignore=shutil.ignore_patterns('_p.html','butiran.js'))
  if qr:Image.open(qr).convert('RGB').save(f'{out}/img/qr.png');k['sumbangan']['qr']='img/qr.png'
  elif k.get('sumbangan'):k['sumbangan']['qr']=''
  if mono:
    m=Image.open(mono).convert('RGBA');m=m.crop(m.getchannel('A').point(lambda a:255 if a>20 else 0).getbbox() or (0,0,*m.size));m.thumbnail((800,800));m.save(f'{out}/img/monogram.png');k['monogram']='img/monogram.png'
  else:k['monogram']=''
  slug_=k.pop('slug',slug)
  open(f'{out}/butiran.js','w').write('/* Butiran kad. Semua teks dan pilihan kad datang dari fail ini. */\nwindow.KAD = '+json.dumps(k,ensure_ascii=False,indent=1)+';\n')
  # meta for link previews
  from datetime import date
  y,mo,d=map(int,k['tarikh'].split('-'));dt=date(y,mo,d)
  p1,p2=k['pengantin'][0]['p'],k['pengantin'][1]['p'];taj=k.get('tajuk') or 'Walimatulurus'
  tpen=f"{HARI[dt.weekday()]}, {d} {BULAN[mo-1]} {y}";tempat=k['tempat']['nama']
  bandar=(k['tempat'].get('alamat') or '').split(',')[-1].strip()
  U=SITE+slug_+'/';e=lambda x:html.escape(x,quote=True)
  desc=f"{tpen} · {tempat}{', '+bandar if bandar else ''}. Sudilah kiranya hadir memeriahkan majlis kami."
  meta=f'''<title>{e(taj)} {e(p1)} &amp; {e(p2)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#7a1527">
<meta property="og:type" content="website">
<meta property="og:locale" content="ms_MY">
<meta property="og:site_name" content="Kad Jemputan Digital">
<meta property="og:url" content="{U}">
<meta property="og:title" content="{e(taj)} {e(p1)} &amp; {e(p2)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{U}img/kongsi.jpg">
<meta property="og:image:secure_url" content="{U}img/kongsi.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{U}img/kongsi.jpg">
<link rel="icon" href="img/kongsi.jpg">'''
  h=open(f'{out}/index.html').read();a=h.index('<!--META-->');b=h.index('<!--/META-->')+len('<!--/META-->')
  open(f'{out}/index.html','w').write(h[:a]+meta+h[b:])
  asyncio.run(share(out,slug_,tema))
  print('ok',out)
async def share(out,slug,tema):
  from serve import attach
  from playwright.async_api import async_playwright
  os.system(f'python3 {os.path.dirname(os.path.abspath(__file__))}/prev.py {out}/index.html {out}/_p.html')
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);await attach(pg)
    await pg.goto(f'https://kad.test/{slug}/_p.html');await pg.wait_for_timeout(2500 if tema=='pintu' else 4600)
    if tema=='raikan':await pg.click('#seal',force=True);await pg.wait_for_timeout(2800)
    if tema=='pintu':
      data=await pg.evaluate("window.__pintu.toDataURL('image/png')")
      im=Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
      im=im.crop((0,345,942,345+494)).resize((1200,630),Image.LANCZOS)
    else:
      # portrait cover centred on a soft blurred copy of itself
      from PIL import ImageFilter
      shot=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
      bg=shot.resize((1200,int(1200*shot.height/shot.width))).crop((0,300,1200,930)).filter(ImageFilter.GaussianBlur(28))
      fg=shot.resize((int(630*shot.width/shot.height),630),Image.LANCZOS)
      bg.paste(fg,((1200-fg.width)//2,0));im=bg
    im.save(f'{out}/img/kongsi.jpg',quality=86,optimize=True,progressive=True)
    await b.close()
  os.remove(f'{out}/_p.html')
main()
