"""Analyze a recorded multi-service uptime probe history, calculate service-level availability, latency percentiles and consecutive failure incidents."""
from collections import defaultdict
from http_probe import summarize

def base_run(data):
    groups = defaultdict(list)
    for r in sorted(data['checks'], key=lambda r: r['time']):
        groups[r['url']].append(r)
    reports = {}
    for url, checks in groups.items():
        delays = sorted((r['latency_ms'] for r in checks if r['up']))
        streak = peak = 0
        incidents = []
        for r in checks:
            if not r['up']:
                streak += 1
                peak = max(peak, streak)
            elif streak:
                incidents.append(streak)
                streak = 0
        if streak:
            incidents.append(streak)
        reports[url] = {'availability': summarize(checks), 'p95_latency_ms': delays[min(len(delays) - 1, max(0, int(0.95 * len(delays) + 0.999) - 1))] if delays else None, 'incidents': len(incidents), 'longest_outage_checks': peak}
    return {'services': reports, 'breached': [url for url, r in reports.items() if r['availability'] < data['target_percent']]}


from incident_windows import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
