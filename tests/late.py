# 深夜(翌4:00)まで置けるか / 主な画面でJSエラーが出ないか
from playwright.sync_api import sync_playwright
import os
ok=lambda c,m:print(('PASS ' if c else 'FAIL ')+m)
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','www','index.html'))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},has_touch=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(1500)
    k=pg.evaluate("document.querySelectorAll('#grid .col')[0].dataset.day")
    ok(pg.locator('#times span:not(.nt)').count()==22,'時刻の目盛りが6時〜翌4時')
    ok(pg.locator('#times .midl').count()==1 and pg.locator('#grid .mid').count()==3,'0時の線と翌日の札')
    pg.evaluate(f"PTTasks.add({{title:'深夜作業',cat:'sky',day:'{k}',start:1380,dur:150}})");pg.wait_for_timeout(400)
    t=pg.evaluate("PTTasks.all().find(t=>t.title==='深夜作業')");ok(t['start']+t['dur']==1530,'23:00〜翌1:30を置ける')
    ok('翌1:30' in pg.inner_text('.ev:has-text("深夜作業")'),'時刻は「翌」付き '+pg.inner_text('.ev:has-text("深夜作業")').replace('\n',' '))
    # 空きタップ(深夜)で翌の時刻
    pg.evaluate("document.getElementById('scroller').scrollTop=99999");pg.wait_for_timeout(300)
    box=pg.locator('.col').nth(1).bounding_box();pg.tap('.col >> nth=1',position={'x':20,'y':box['height']-30});pg.wait_for_timeout(700)
    ok('翌3:' in pg.inner_text('#laSlot'),'深夜の空きタップは「翌3:00」 '+pg.inner_text('#laSlot'))
    pg.click('#lfAdd [data-close]');pg.wait_for_timeout(300)
    for v in ('grow','log','todo'):pg.evaluate(f"PTNav.go('{v}')");pg.wait_for_timeout(600)
    ok(not errs,'JSエラーなし '+str(errs))
    # 深夜1時に開いたとき: 今の線は前の日の列
    pg2=b.new_page(viewport={'width':390,'height':844});pg2.add_init_script("(()=>{const R=Date,f=new R();f.setHours(1,30,0,0);const T=f.getTime(),o=R.now();window.Date=class extends R{constructor(...a){super(...(a.length?a:[T+(R.now()-o)]))}static now(){return T+(R.now()-o)}}})()")
    pg2.goto(URL);pg2.wait_for_timeout(1500)
    cols=pg2.evaluate("[...document.querySelectorAll('#grid .col')].map(c=>!!c.querySelector('.now'))")
    ok(any(cols),'深夜1時は今の線が出る '+str(cols))
