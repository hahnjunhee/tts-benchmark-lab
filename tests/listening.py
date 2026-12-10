import json,os,shutil
from playwright.sync_api import sync_playwright
from pathlib import Path
from threading import Thread
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
os.chdir(Path(__file__).resolve().parent.parent)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    page.goto('http://127.0.0.1:'+str(server.server_port))
    page.wait_for_selector('audio')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    count=page.locator('audio').count()
    assert count
    def export():
        with page.expect_download() as d:page.locator('#download').click()
        return json.load(open(d.value.path()))
    assert not any('model' in e for e in export()['entries'])
    assert page.locator('#reveal').is_disabled()
    for i in range(6):
        page.locator('#script').select_option(index=i)
        for card in page.locator('article').all():
            card.locator('audio').evaluate("""async a=>{a.muted=true;a.playbackRate=8;await a.play();if(!Number.isFinite(a.duration))await new Promise(r=>a.addEventListener('loadedmetadata',r,{once:true}));a.currentTime=Math.max(0,a.duration-0.12); await new Promise((r,j)=>{a.onended ? a.addEventListener('ended',r,{once:true}):j('missing handler')})}""")
            for s in card.locator('select').all():s.select_option('3')
    page.reload()
    page.locator('#reveal').click()
    output=export()
    assert all(e.get('sha256') and e.get('model') for e in output['entries'])
    assert len(output['entries'])==count*6
    assert '60.0점' in page.locator('#results').inner_text()
    print('Mobile 390px QA passed. Samples:',count*6,'Native WAV playback, ratings, reload, reveal, export. Synthetic test scores discarded.')
    b.close()
server.shutdown()
