import argparse
import json
import time
import urllib.request
import urllib.error
from urllib.parse import urlsplit

def check(url, timeout=3):
    if urlsplit(url).scheme not in ('http', 'https'):
        raise ValueError('HTTP(S) required')
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            status = response.status
    except urllib.error.HTTPError as exc:
        status = exc.code
    except (urllib.error.URLError, TimeoutError):
        status = None
    return {'url': url, 'status': status, 'up': status is not None and 200 <= status < 400, 'latency_ms': round((time.monotonic() - start) * 1000, 1)}

def summarize(results):
    return round(100 * sum((r['up'] for r in results)) / len(results), 2) if results else None
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('url')
    p.add_argument('--checks', type=int, default=3)
    p.add_argument('--interval', type=float, default=1)
    a = p.parse_args()
    results = []
    for i in range(a.checks):
        results.append(check(a.url))
        if i + 1 < a.checks:
            time.sleep(a.interval)
    print(json.dumps({'uptime_percent': summarize(results), 'checks': results}, indent=2))
