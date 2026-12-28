"""Run from the project root with Python Playwright and Chromium."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from shutil import which
import os
from playwright.sync_api import expect, sync_playwright
from daylight import check_daylight
from weather_clock import check_weather_clock

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
    def translate_path(self, path):
        return super().translate_path('/'+path.removeprefix('/Stillboard/'))

server = ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}/Stillboard/'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'] if os.getuid()==0 else [])
    for name,w,h in [('desktop',1440,900),('mobile',390,844)]:
        ctx = browser.new_context(viewport=dict(width=w,height=h),timezone_id='Asia/Hong_Kong',locale='zh-HK')
        ctx.route('**/*',lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda exc: errors.append(str(exc)))
        page.on('response',lambda r: errors.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base+'?test=redact#home')
        page.wait_for_timeout(1600)
        print(name,errors,page.inner_text('body')[:115],flush=True)
        if os.getenv('CAPTURE'): page.screenshot(path='screenshots/'+name+'.png')
        assert page.locator('#clock').text_content()!='--:--'
        page.locator('#share').click(timeout=4000)
        assert page.locator('#address').inner_text()==base
        assert page.locator('#qr svg').count()==1
        page.wait_for_function('!!navigator.serviceWorker.controller',timeout=10000)
        revision = page.locator('script[data-sw-version]').get_attribute('data-sw-version')
        assert revision and page.evaluate('navigator.serviceWorker.controller.scriptURL') == base+'sw.js?v='+revision
        ctx.set_offline(True)
        page.reload(timeout=10000)
        page.wait_for_function("document.querySelector('#clock').textContent !== '--:--'")
        page.get_by_role('button', name='天氣鐘', exact=True).click()
        expect(page.get_by_role('region', name='香港即時天氣')).to_contain_text('暫時未能取得天氣')
        expect(page.get_by_text('按此重試')).to_be_visible()
        page.wait_for_function("document.querySelector('#clock-photo').naturalWidth >= 1920")
        page.get_by_role('button', name='時鐘字體').click()
        page.evaluate('document.fonts.ready')
        assert page.evaluate('[...document.fonts].filter(f => f.status === "loaded").length >= 6')
        page.get_by_role('button', name='電子鐘').click()
        page.get_by_role('button', name='套用').click()
        page.reload(timeout=10000)
        expect(page.locator('.digits')).to_have_attribute('data-typeface', 'digital')
        assert not errors, errors
        ctx.close()
    check_daylight(browser, base)
    check_weather_clock(browser, base)
    browser.close()
server.shutdown()
