# Playwright helper: serve the repo folder at https://kad.test/ without running a server
import mimetypes,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
async def attach(page):
  async def h(route):
    from urllib.parse import urlparse,unquote
    p=unquote(urlparse(route.request.url).path)
    if p.endswith('/'):p+='index.html'
    f=ROOT+p
    if os.path.isfile(f):
      await route.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
    else: await route.fulfill(status=404,body='nf')
  await page.route('https://kad.test/**',h)
