"""Test di stress semplificato (solo a scopo didattico).

Esegue richieste ripetute verso un endpoint e calcola:
- tempo medio di risposta
- richieste al secondo (approssimazione)
- percentili semplici

Uso:
  python stress_test.py --url http://127.0.0.1:5000/api/pazienti --requests 200 --workers 20

Requisiti:
- backend avviato
"""

from __future__ import annotations

import argparse
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import urlopen


def one_call(url: str) -> float:
    t0 = time.perf_counter()
    with urlopen(url, timeout=10) as resp:
        _ = resp.read()  # consumiamo il body
        if resp.status >= 400:
            raise RuntimeError(f"HTTP {resp.status}")
    return (time.perf_counter() - t0) * 1000.0


def percentile(values, p: float) -> float:
    if not values:
        return 0.0
    vs = sorted(values)
    k = int(round((p / 100.0) * (len(vs) - 1)))
    return vs[max(0, min(k, len(vs) - 1))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', required=True)
    ap.add_argument('--requests', type=int, default=200)
    ap.add_argument('--workers', type=int, default=20)
    args = ap.parse_args()

    url = args.url
    n = args.requests
    workers = args.workers

    times = []
    t_start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(one_call, url) for _ in range(n)]
        for f in as_completed(futs):
            times.append(f.result())

    total_s = time.perf_counter() - t_start
    avg = statistics.mean(times) if times else 0.0
    p50 = percentile(times, 50)
    p90 = percentile(times, 90)
    p95 = percentile(times, 95)

    rps = n / total_s if total_s > 0 else 0.0

    print(f"URL: {url}")
    print(f"Richieste: {n} | Concorrenza: {workers}")
    print(f"Durata totale: {total_s:.2f} s")
    print(f"Richieste/s: {rps:.1f}")
    print(f"Tempo medio: {avg:.1f} ms")
    print(f"P50: {p50:.1f} ms | P90: {p90:.1f} ms | P95: {p95:.1f} ms")


if __name__ == '__main__':
    main()
