# 通知: タスクの時間 / 朝の体重(記録するまで10分ごと)。疑似LocalNotifications
from playwright.sync_api import sync_playwright
import os
ok=lambda c,m:print(('PASS ' if c else 'FAIL ')+m)
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','www','index.html'))
CLOCK="(()=>{const R=Date,f=new R(2026,11,30,%d,%d,0),T=f.getTime(),o=R.now();window.Date=class extends R{constructor(...a){super(...(a.length?a:[T+(R.now()-o)]))}static now(){return T+(R.now()-o)}}})();"
SHIM="""window.__P={};window.__D=[];window.__perm='%s';window.__asked=0;window.__cb=null;window.__ch=[];
window.Capacitor={isNativePlatform:()=>true,Plugins:{Haptics:{impact:async()=>{}},LocalNotifications:{
 checkPermissions:async()=>({display:window.__perm}),requestPermissions:async()=>{window.__asked++;if(window.__perm==='prompt')window.__perm='granted';return{display:window.__perm}},
 createChannel:async c=>{window.__ch.push(c.id)},getPending:async()=>({notifications:Object.values(window.__P)}),
 schedule:async o=>{for(const n of o.notifications){if(n.schedule.at.getTime()<=Date.now())throw new Error('past');window.__P[n.id]={...n,t:n.schedule.at.getTime()}}return{notifications:[]}},
 cancel:async o=>{o.notifications.forEach(n=>delete window.__P[n.id])},
 getDeliveredNotifications:async()=>({notifications:window.__D}),removeDeliveredNotificationsById:async o=>{window.__D=window.__D.filter(d=>!o.ids.includes(d.id))},
 addListener:async(n,f)=>{window.__cb=f;return{remove(){}}}}}};"""
Q=lambda k:f"Object.values(__P).filter(n=>n.extra.k==='{k}').sort((a,b)=>a.t-b.t).map(n=>{{const d=new Date(n.t);return[n.title,d.getDate(),d.getHours()*60+d.getMinutes(),n.body]}})"
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(perm='prompt',h=6,m=0,shim=True):
        c=b.new_context(viewport={'width':390,'height':844},has_touch=True);pg=c.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
        pg.add_init_script(CLOCK%(h,m)+(SHIM%perm if shim else ''));pg.goto(URL);pg.wait_for_timeout(2200);return pg
    pg=page()
    ok(pg.evaluate("__asked")==1,'最初に1回だけ許可を聞く');ok(sorted(pg.evaluate("__ch"))==['task','weight'],'通知の種類を2つ作る')
    W=pg.evaluate(Q('weight'));t0=[w for w in W if w[1]==30]
    ok([w[2] for w in t0]==[420+i*10 for i in range(12)],'今朝は7:00から10分ごとに12回')
    ok(len(W)==14*12,'14日先まで予約 '+str(len(W)));ok(len(pg.evaluate("Object.keys(__P)"))<500,'Androidの上限500件以内')
    ok(pg.evaluate(Q('task'))==[],'最初から入っている見本では鳴らさない')
    pg.evaluate("PTTasks.remove(PTTasks.all().map(t=>t.id))");pg.wait_for_timeout(900)
    pg.evaluate("PTTasks.add({title:'英語',day:'2026-12-30',start:600,dur:60,memo:'単語帳\\n2行目'})");pg.wait_for_timeout(1100)
    T=pg.evaluate(Q('task'));ok(T==[['英語',30,600,'10:00〜11:00 ・ 単語帳']],'タスクの時間に1回 '+str(T))
    pg.evaluate("PTTasks.update(PTTasks.all().find(t=>t.title==='英語').id,{start:645})");pg.wait_for_timeout(1100)
    ok([t[2] for t in pg.evaluate(Q('task'))]==[645],'動かすと通知も動く(前のは消える)')
    pg.evaluate("PTTasks.add({title:'夜勤',day:'2026-12-30',start:1500,dur:60})");pg.wait_for_timeout(1100)
    ok(['夜勤',31,60] in [t[:3] for t in pg.evaluate(Q('task'))],'翌1:00の予定は次の日の1:00に鳴る')
    pg.evaluate("PTTasks.update(PTTasks.all().find(t=>t.title==='英語').id,{done:true})");pg.wait_for_timeout(1100)
    ok('英語' not in [t[0] for t in pg.evaluate(Q('task'))],'完了したら鳴らない')
    pg.evaluate("PTTasks.update(PTTasks.all().find(t=>t.title==='夜勤').id,{day:null})");pg.wait_for_timeout(1100)
    ok(pg.evaluate(Q('task'))==[],'トレイに戻すと鳴らない')
    # 体重の通知を押す → 体重の画面 → 保存で止まる
    pg.evaluate("window.__D=[{id:Object.values(__P).find(n=>n.extra.k==='weight').id}];__cb({notification:{extra:{k:'weight'}}})");pg.wait_for_timeout(900)
    ok(pg.locator('#lfDone.show').count()==1 and pg.locator('[data-rtab=weight].on').count()==1,'通知を押すと体重の記録が開く')
    pg.click('#ldOk');pg.wait_for_timeout(1100)
    ok([w for w in pg.evaluate(Q('weight')) if w[1]==30]==[],'記録したら今日の残りは鳴らない');ok(len([w for w in pg.evaluate(Q('weight')) if w[1]==31])==12,'明日の分は残る')
    ok(pg.evaluate("__D.length")==0,'出ていた体重の通知も消える')
    # タスクの通知を押す
    pg.evaluate("__cb({notification:{extra:{k:'task',id:PTTasks.all().find(t=>t.title==='英語').id}}})");pg.wait_for_timeout(900)
    ok(pg.locator('#lfAdd.show').count()==1 and pg.input_value('#laName')=='英語','タスクの通知を押すとそのタスクが開く');pg.evaluate("PTLife.back()")
    # 設定
    pg.evaluate("document.getElementById('tsheet').classList.add('show')");pg.wait_for_timeout(500);pg.locator('.ntc').scroll_into_view_if_needed()
    for _ in range(2):pg.locator('.ntc [data-at="15"]').click()
    pg.wait_for_timeout(1200);ok(pg.inner_text('#ntAt')=='7:30' and pg.evaluate(Q('weight'))[0][2]==450,'時刻を変えると予約も変わる')
    pg.click('.ntc [data-n=weight]');pg.wait_for_timeout(500);ok(pg.evaluate(Q('weight'))==[] and pg.locator('#ntAt').count()==0,'体重をOFF')
    pg.click('.ntc [data-n=weight]');pg.wait_for_timeout(500);ok(len(pg.evaluate(Q('weight')))==13*12,'ONに戻す')
    n=len(pg.evaluate("Object.keys(__P)"));pg.reload();pg.wait_for_timeout(2200);ok(pg.evaluate("__asked")==0,'2回目の起動では聞かない')
    ok(not pg.errs,'JSエラーなし '+str(pg.errs))
    pg=page(h=7,m=25);ok([w[2] for w in pg.evaluate(Q('weight')) if w[1]==30]==[430+i*10 for i in range(2,11)],'途中で開いたら残りの回だけ(過ぎた分は鳴らさない)')
    pg=page('denied');ok(pg.evaluate("Object.keys(__P).length")==0 and '許可' in pg.evaluate("document.querySelector('.ntc').textContent"),'許可がなければ理由を出す');ok(not pg.errs,'許可なし: エラーなし')
    pg=page(shim=False);ok('入れ直す' in pg.evaluate("document.querySelector('.ntc').textContent") and not pg.errs,'古いアプリでは入れ直しの案内 '+str(pg.errs))
