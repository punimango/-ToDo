# 日をまたぐ予定(睡眠など)
from playwright.sync_api import sync_playwright
import os
ok=lambda c,m:print(('PASS ' if c else 'FAIL ')+m)
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','www','index.html'))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},has_touch=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(1500)
    k=pg.evaluate("document.querySelectorAll('#grid .col')[0].dataset.day")
    pg.evaluate(f"PTTasks.add({{title:'睡眠',cat:'sky',day:'{k}',start:1410,dur:450}})");pg.wait_for_timeout(400)  # 23:30〜翌7:00
    sid=pg.evaluate("PTTasks.all().find(t=>t.title==='睡眠').id")
    els=pg.locator(f'.ev[data-id="{sid}"]');ok(els.count()==2,'2つの列にまたがって出る')
    c0=pg.evaluate(f"document.querySelectorAll('#grid .col')[0].querySelector('.ev[data-id=\"{sid}\"]').className");c1=pg.evaluate(f"document.querySelectorAll('#grid .col')[1].querySelector('.ev[data-id=\"{sid}\"]')?.className||''")
    ok('cut' in c0 and 'cont' in c1,'前の日は「翌日へ」、次の日は「前の日から」')
    t1=pg.inner_text(f'#grid .col >> nth=1 >> .ev[data-id="{sid}"]');ok('前日から' in t1,'続きに「前日から」')
    h=pg.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--h'))")
    hh=pg.evaluate(f"document.querySelectorAll('#grid .col')[1].querySelector('.ev[data-id=\"{sid}\"]').offsetHeight");ok(abs(hh-(h-3))<3,'次の日は6:00〜7:00の長さ')
    # 編集の時間ステッパー
    pg.evaluate(f"PTEdit(PTTasks.all().find(t=>t.id==='{sid}'))");pg.wait_for_timeout(500)
    ok(pg.is_visible('#laTimeW') and pg.inner_text('#laTs')=='23:30' and pg.inner_text('#laTe')=='翌7:00','編集に時間 はじめ/おわり')
    for _ in range(4):pg.click('#laTimeW [data-ts="e"][data-v="15"]')
    ok(pg.inner_text('#laTe')=='翌8:00','おわりを+15分ずつ')
    pg.click('#laTimeW [data-ts="s"][data-v="-15"]');ok(pg.inner_text('#laTs')=='23:15','はじめを-15分')
    pg.click('#laOk');pg.wait_for_timeout(400)
    t=pg.evaluate(f"PTTasks.all().find(t=>t.id==='{sid}')");ok(t['start']==1395 and t['start']+t['dur']==1920,'保存すると時間が変わる '+str((t['start'],t['dur'])))
    # 続きの部分は長押しで動かない・押すと編集
    pg.tap(f'#grid .col >> nth=1 >> .ev[data-id="{sid}"] b');pg.wait_for_timeout(500);ok(pg.locator('#lfAdd.show').count()==1,'続きを押すと編集が開く')
    pg.evaluate("PTLife.back()");pg.wait_for_timeout(300)
    # 空きタップでも時間を決めて追加
    pg.evaluate("document.getElementById('scroller').scrollTop=0");pg.wait_for_timeout(200)
    box=pg.locator('.col').nth(2).bounding_box();pg.tap('.col >> nth=2',position={'x':20,'y':30});pg.wait_for_timeout(700)
    ok(pg.is_visible('#laTimeW'),'空きタップでも時間を決められる')
    for _ in range(4):pg.click('#laTimeW [data-ts="e"][data-v="15"]')
    pg.fill('#laName','朝ラン');pg.click('#laOk');pg.wait_for_timeout(400)
    t=pg.evaluate("PTTasks.all().find(t=>t.title==='朝ラン')");ok(t and t['dur']==120,'決めた長さで入る '+str(t and t['dur']))
    # 長押しで連続
    pg.evaluate(f"PTEdit(PTTasks.all().find(t=>t.title==='朝ラン'))");pg.wait_for_timeout(500)
    bt=pg.locator('#laTimeW [data-ts="e"][data-v="15"]').bounding_box();pg.mouse.move(bt['x']+5,bt['y']+5);pg.mouse.down();pg.wait_for_timeout(900);pg.mouse.up()
    ok(pg.inner_text('#laTe')!='8:00','長押しで連続して進む '+pg.inner_text('#laTe'))
    pg.evaluate("PTLife.back()");pg.wait_for_timeout(300)
    for v in ('grow','log','todo'):pg.evaluate(f"PTNav.go('{v}')");pg.wait_for_timeout(500)
    ok(not errs,'JSエラーなし '+str(errs))
