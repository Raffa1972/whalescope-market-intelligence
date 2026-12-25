"""Read-only public feeds. Never forward arbitrary user URLs or wallet history."""
from functools import lru_cache
import json
import re
import time
from urllib.request import Request, urlopen

NETWORKS = {'solana':'solana', 'eth':'ethereum', 'base':'base', 'bsc':'bsc'}
SOURCES = {
    'migration':'https://launch-mint-v1.raydium.io/get/list?sort=new',
    'listing':'https://api.exchange.coinbase.com/products',
    'profiles':'https://api.dexscreener.com/token-profiles/latest/v1',
}


def source(path):
    if path in SOURCES:
        return SOURCES[path]
    kind, network, *args = path.split('/')
    chain = NETWORKS[network]
    if kind == 'pools' and not args:
        return f'https://api.geckoterminal.com/api/v2/networks/{network}/new_pools'
    address, = args
    pattern = r'[1-9A-HJ-NP-Za-km-z]{32,44}' if network == 'solana' else r'0x[0-9A-Fa-f]{40}'
    if not re.fullmatch(pattern, address):
        raise ValueError
    if kind == 'token':
        return f'https://api.dexscreener.com/tokens/v1/{chain}/{address}'
    if kind == 'risk':
        if network == 'solana':
            return f'https://api.rugcheck.xyz/v1/tokens/{address}/report/summary'
        number = {'eth':1,'base':8453,'bsc':56}[network]
        return f'https://api.honeypot.is/v2/IsHoneypot?address={address}&chainID={number}'
    raise ValueError


@lru_cache(maxsize=32)
def read_feed(url, bucket):
    with urlopen(Request(url, headers={'Accept':'application/json','User-Agent':'WhaleScope/2'}), timeout=12) as response:
        data = json.loads(response.read(4_000_000))
    if url == SOURCES['listing']:
        data = [x['id'] for x in data if x['status']=='online' and not x.get('trading_disabled')]
    return json.dumps({'received':int(time.time()),'data':data}, allow_nan=False).encode()


def radar(path):
    try:
        return read_feed(source(path), int(time.time()//45))
    except (ValueError, KeyError, OSError, TypeError, IndexError):
        return b'{"error":"Data tidak tersedia. Periksa jaringan, alamat atau batas API."}'
