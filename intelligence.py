"""Public headline aggregation and local, read-only wallet screening."""
import json
import math
import re
import sqlite3
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from functools import lru_cache
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

FEEDS = {
    'CoinDesk': 'https://www.coindesk.com/arc/outboundfeeds/rss/',
    'Decrypt': 'https://decrypt.co/feed',
    'Cointelegraph': 'https://cointelegraph.com/rss',
}
TOPICS = {
    'Meme': r'meme|dogecoin|\bdoge\b|shiba|\bpepe\b|pump\.fun|bonk|\bwif\b',
    'Makro & regulasi': r'\bfed\b|rates? cut|inflation|regulat|\bsec\b|legislat|senate|\betfs?\b|treasury|interest rate|policy|bill\b',
    'Risiko': r'hack|scam|exploit|breach|rug pull|stolen|phishing',
    'Teknologi': r'upgrade|launch|layer.?2|mainnet|roadmap|\bai\b|stablecoin|tokenization',
    'Solana': r'solana|\bsol\b',
    'Ethereum': r'ethereum|\beth\b|\bbase\b',
    'Bitcoin': r'bitcoin|\bbtc\b',
}


def articles(name):
    url = FEEDS[name]
    domain = urlsplit(url).hostname.removeprefix('www.')
    with urlopen(Request(url, headers={'User-Agent':'WhaleScope RSS/1.0'}), timeout=8) as response:
        raw = response.read(1_500_000)
    if b'<!ENTITY' in raw.upper():
        raise ValueError
    out = []
    for item in ElementTree.fromstring(raw).iter('item'):
        title = (item.findtext('title') or '').strip()
        link = (item.findtext('link') or '').strip()
        parsed = urlsplit(link)
        if not title or parsed.scheme != 'https' or parsed.hostname not in (domain, 'www.'+domain):
            continue
        try:
            ts = int(parsedate_to_datetime(item.findtext('pubDate')).timestamp())
        except (ValueError, TypeError, OverflowError, AttributeError):
            continue
        tags = [k for k, pattern in TOPICS.items() if re.search(pattern, title, re.I)]
        out.append(dict(source=name, title=title[:320], url=link, ts=ts, tags=tags or ['Pasar']))
    return out


@lru_cache(maxsize=2)
def news(bucket):
    items, missing = {}, []
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {k:pool.submit(articles,k) for k in FEEDS}
        for name, job in jobs.items():
            try:
                rows = job.result()
                if not rows:
                    missing.append(name)
                for row in rows:
                    items.setdefault(row['title'].casefold(),row)
            except (OSError, ValueError, ElementTree.ParseError, LookupError):
                missing.append(name)
    return dict(items=sorted(items.values(),key=lambda r:-r['ts']), missing=missing, fetched=int(time.time()))


def score(address, quote, rows, now):
    # Only count flat-to-flat cycles. Partial sales do not create extra wins.
    positions, profits, closed, seen = {}, defaultdict(float), [], set()
    first, errors = now, 0
    for r in rows:
        mint, sig = r['mint'], r['signature']
        try:
            ts, qty, value = map(float, (r['timestamp'],r['quantity'],r['amount']))
            if not all(math.isfinite(v) and v>0 for v in (ts,qty,value)) or ts>now or not mint or not sig:
                raise ValueError
        except (ValueError,TypeError):
            errors += 1
            continue
        if (sig,mint) in seen:
            errors += 1
            continue
        seen.add((sig,mint))
        first=min(first,ts)
        held, cost, proceeds = positions.get(mint,(0,0,0))
        if r['side']=='BUY':
            positions[mint]=(held+qty,cost+value*1.005,proceeds)
        elif r['side']=='SELL' and held and qty<=held*(1+1e-8):
            proceeds += value*.995
            if held-qty <= held*1e-8:
                positions.pop(mint)
                if ts>=now-30*86400:
                    pnl=proceeds-cost
                    closed.append(pnl)
                    profits[mint]+=pnl
            else:
                positions[mint]=(held-qty,cost,proceeds)
        else:
            errors+=1
    count=len(closed)
    gross=sum(max(0,x) for x in closed)
    loss=sum(max(0,-x) for x in closed)
    wins=sum(x>0 for x in closed)
    peak=balance=dd=0
    for pnl in closed:
        balance+=pnl
        peak=max(peak,balance)
        dd=max(dd,peak-balance)
    # Conservative drawdown relative to final net gains, not portfolio capital.
    drawdown=100*dd/balance if balance>0 else None
    share=100*max(profits.values())/balance if balance>0 else None
    days=int((now-first)/86400)
    reasons=[]
    if days<90: reasons.append('Riwayat <90 hari')
    if count<50: reasons.append('Posisi <50')
    if count and wins/count<.55: reasons.append('Win rate <55%')
    if balance<=0: reasons.append('PnL ≤0')
    if gross<1.5*loss: reasons.append('PF <1,5')
    if drawdown is not None and drawdown>=30: reasons.append('Penurunan ≥30% laba')
    if share is not None and share>=40: reasons.append('Satu mint ≥40% laba')
    if errors: reasons.append('Data tidak lengkap / ganda')
    return dict(address=address,quote=quote,days=days,count=count,wr=100*wins/count if count else None,
                pf=gross/loss if loss else ('∞' if gross else None),net=balance,dd=drawdown,
                share=share,reasons=reasons,open=len(positions))


def screen(root):
    now=int(time.time())
    groups=defaultdict(list)
    try:
        with sqlite3.connect((root/'tracker.db').as_uri()+'?mode=ro',uri=True,timeout=4) as db:
            db.row_factory=sqlite3.Row
            for r in db.execute('SELECT address,quote,mint,signature,timestamp,quantity,amount,side FROM trades ORDER BY CAST(timestamp AS REAL),rowid'):
                if r['address'] and r['quote'] in ('SOL','USDC','USDT'):
                    groups[r['address'],r['quote']].append(r)
    except sqlite3.Error:
        return {'error':'Database tracker belum tersedia atau skema trades tidak cocok.'}
    return {'scores':[score(a,q,rs,now) for (a,q),rs in groups.items()]}
