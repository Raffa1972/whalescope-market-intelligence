"""Offline correctness and latency check. No network or real wallets."""
import csv, platform, statistics, sys, time
import terminal

def run(size):
    rows = [dict(address='1'*32, quote='SOL', side='BUY' if i%2==0 else 'SELL',
                 amount=2 if i%2==0 else 3, delay_s=i%10) for i in range(size)]
    expected = [dict(address='1'*32,quote='SOL',buys=size//2,sells=size//2,
                     buy=size, sell=1.5*size,median_delay=4.5)]
    samples = []
    for i in range(31):
        start = time.perf_counter_ns()
        result = terminal.analytics(rows)
        elapsed = (time.perf_counter_ns()-start)/1e6
        if result != expected:
            raise ValueError(result)
        if i:
            samples.append(elapsed)
    return [size,len(samples),round(statistics.median(samples),3),
            round(sorted(samples)[28],3),platform.system(),platform.machine(),platform.python_version()]

if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['rows','runs','median_ms','p95_ms','os','arch','python'])
    for size in (100,1000,5000):
        w.writerow(run(size))
