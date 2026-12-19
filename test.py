"""Deterministic synthetic protocol fixture for QA only; never shipped as market data."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, time, math
p=Path(__file__).parent
now=int(time.time()*1000)//3600000*3600000
wallets=[{'name':'Alpha','address':'a'},{'name':'Other','address':'b'}]
rows=[{'wallet':w['name'],'address':w['address'],'signature':str(i),'timestamp':str(now//1000),'observed':str(now//1000),'side':'BUY','mint':'mint'+str(i),'symbol':'TEST'+str(i),'quote':'SOL','amount':'1','quantity':'100','entry_quote':'.01','balance_after':'100'} for i,w in enumerate(wallets)]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=__import__('os').getenv('CHROME_PATH'),headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=2)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 # Inject mock transport before source runs. Fixture deliberately not part of production HTML.
 mock='''<script>
const N=NOW;let seq=100;
window.fetch=async(url)=>{const u=new URL(url,'http://localhost');let d;if(u.pathname==='/api')d=DB;
else if(u.pathname.endsWith('/ticker/24hr'))d=['BTC','ETH','BNB','XRP','SOL','TRX','ZEC','DOGE','LINK','ADA'].map(s=>({symbol:s+'USDT',lastPrice:'100',priceChangePercent:'2',highPrice:'105',lowPrice:'95',quoteVolume:'99999'}));
else if(u.pathname.endsWith('/depth'))d={lastUpdateId:100,bids:[['99.9','8'],['99.8','4']],asks:[['100.1','7'],['100.2','3']]};
else if(u.pathname.endsWith('/klines')){const end=+(u.searchParams.get('endTime')||N+3600000-1),last=Math.floor(end/3600000)*3600000;d=Array.from({length:1000},(_,j)=>{let t=last-(999-j)*3600000,i=(t-N)/3600000,c=100+Math.sin(i/18)*6+Math.sin(i/4);return [t,c-.1,c+.4,c-.4,c,10+Math.abs(Math.sin(i))*10,t+3599999]})}else return {ok:false,status:404};
return {ok:true,json:async()=>d}};
window.WebSocket=class{constructor(url){this.url=url;this.readyState=1;setTimeout(()=>{this.onopen?.();if(!url.includes('bybit')&&!url.includes('okx'))setTimeout(()=>{this.emit({data:{e:'depthUpdate',U:101,u:101,b:[['99.9','9']],a:[]}});this.emit({data:{e:'aggTrade',a:1,T:Date.now(),p:'100',q:'2',m:false}})},100)},20)}
emit(m){this.onmessage?.({data:JSON.stringify(m)})}
send(){const ts=Date.now(),b=[['99','5']],a=[['101','4']];
if(this.url.includes('okx')){this.emit({arg:{channel:'books5'},data:[{bids:b,asks:a,ts}]});this.emit({arg:{channel:'trades'},data:[{px:100,sz:1200,side:'sell',tradeId:'19',ts}]});return}
this.emit({topic:'orderbook.50.BTCUSDT',type:'snapshot',ts,data:{b,a,u:99}});
this.emit({topic:'orderbook.50.BTCUSDT',type:'delta',ts,data:{b:[['99','6']],a:[],u:100}});
this.emit({topic:'publicTrade.BTCUSDT',data:[{T:ts,p:100,v:1500,S:'Buy',i:'big'}]});
this.emit({topic:'tickers.BTCUSDT',data:{fundingRate:0.0001,openInterest:333,markPrice:100,indexPrice:99}});
this.emit({topic:'allLiquidation.BTCUSDT',data:[{T:ts,v:5,p:99,S:'Buy'}]})}
close(){}};
</script>'''.replace('NOW',str(now)).replace('DB',json.dumps({'wallets':wallets,'rows':rows,'stats':[],'engine':'C++17','ready':True,'tracker':'external'}))
 page.set_content((p/'terminal.html').read_text().replace('<script>',mock+'<script>',1))
 page.on("console",lambda msg: errors.append(msg.text) if msg.type=='error' else None)
 page.set_default_timeout(4000)
 page.wait_for_function("document.querySelector('#chartstatus').textContent.includes('5000 closed')",timeout=4000)
 page.wait_for_function("document.querySelector('#cstatus').textContent.includes('synchronized')")
 page.wait_for_timeout(1400);print(errors,page.locator("#deltaValue").inner_text())
 assert page.locator("#deltaValue").inner_text()=="200 USDT"
 with page.expect_download(timeout=3000) as dl: page.locator("#saveFlow").click()
 data=json.loads(dl.value.path().read_text());assert data["depth"] and data["cvd"][-1]["cvd"]==200
 assert "3/3" in page.locator("#summary5").inner_text(),(errors,page.locator("#summary5").inner_text())
 with page.expect_download(timeout=3000) as dl: page.locator("#contextExport").click()
 context=json.loads(dl.value.path().read_text())
 assert context["schema"]=="market-context/v1" and context["symbol"]=="BTCUSDT"
 assert context["market"]=="spot" and len(context["venues"])==3
 assert all(0 <= context["captured_at_ms"]-v["observed_at_ms"] < 10000 for v in context["venues"])
 assert all(v["bid_notional"]>0 and v["ask_notional"]>0 for v in context["venues"])
 assert {v["venue"] for v in context["venues"]}=={"Binance","Bybit","OKX"}
 if __import__("os").getenv("CONTEXT_TEST_OUTPUT"):
  Path(__import__("os").environ["CONTEXT_TEST_OUTPUT"]).write_text(json.dumps(context))
 page.get_by_text("Paper trading · simulasi beli spot").click();page.locator("#paperOpen").click();page.locator("#paperClose").click();assert "Ditutup" in page.locator("#paperInfo").inner_text()
 assert page.locator("#prints tr[data-n]").count()==2
 page.locator("#prints tr").first.click()
 assert 'ID ' in page.locator('#inspect').inner_text()
 page.locator('[data-mode=Futures]').click()
 page.locator("#contextExport").click()
 assert page.locator("#contextStatus").inner_text()=="Pilih Global."
 assert "333" in page.locator("#summary5").inner_text()
 assert "Long" in page.locator("#liq").text_content()
 page.locator('[data-mode=Spot]').click()
 assert page.locator("#prints tr[data-n]").count()==0
 page.locator('[data-mode=Global]').click()
 assert page.locator('#cbids .ob').count()>0
 assert page.evaluate("WhaleResearch.applyDepth(100,[[99,2]],[[101,3]],{U:101,u:102,b:[[99,0]],a:[[101,4]]})") == {'ok':True,'last':102,'b':[],'a':[[101,4]]}
 assert not page.evaluate("WhaleResearch.applyDepth(100,[],[],{U:103,u:104,b:[],a:[]}).ok")
 assert page.locator('#chm h4').count()==6
 page.locator('#oos').select_option('oos');assert 'OOS' in page.locator('#chm h4').first.inner_text()
 page.locator('#ema20').uncheck();page.locator('#resetChart').click()
 page.locator('#aitrain').click();page.wait_for_function("document.querySelector('#aiout').textContent.includes('Test accuracy')",timeout=60000)
 page.wait_for_timeout(1300)
 assert not errors, errors
 page.evaluate("window.scrollTo(0,0)")
 page.evaluate("""()=>{const label=document.createElement("div");label.textContent="OFFLINE TEST  /  SYNTHETIC DATA";label.style="position:fixed;right:15px;bottom:15px;z-index:9999;background:#ffae38;color:black;padding:10px;font-weight:bold";document.body.append(label)}""")
 page.screenshot(path=str(p/'qa_desktop.png'),full_page=False)
 page.evaluate("""()=>{data.rows.unshift({...data.rows[0],signature:"newwhale",amount:60});notifyWallet()}""");page.locator("#jumpSwap").click();assert "60" in page.locator("#detail").inner_text();page.evaluate("()=>{data.rows.shift();document.querySelector('#search').value='';render()}")
 page.locator("#walletfilter").select_option("a")
 assert page.locator('#feed tr').count()==1
 page.locator('#bigOnly').check()
 assert page.locator('#feed tr[data-i]').count()==0
 page.locator('#minSol').fill('1')
 assert page.locator('#feed tr[data-i]').count()==1
 assert page.locator('#token option').count()==1
 page.get_by_role('button',name='Crypto market').click()
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(300)
 page.evaluate("window.scrollTo(0,0)")
 page.screenshot(path=str(p/'qa_mobile.png'))
 assert not errors,errors
 print('PASS: mock WS snapshot+diff, gap/delete, book, chart indicators, IS/OOS, real MLP training, wallet isolation, mobile; no page errors.')
 browser.close()

