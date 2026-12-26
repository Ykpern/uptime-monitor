"""Availability incident segmentation, MTTR and latency percentiles."""

from collections import defaultdict
from math import ceil

def analyze(data):
    grouped=defaultdict(list)
    for check in data["checks"]: grouped[check["url"]].append(check)
    services={}
    for name,checks in grouped.items():
        checks.sort(key=lambda x:x["time"])
        started=None; incidents=[]
        for row in checks:
            if not row["up"] and started is None: started=row["time"]
            elif row["up"] and started is not None:
                incidents.append({"start":started,"duration":row["time"]-started}); started=None
        latencies=sorted(r["latency_ms"] for r in checks if r["up"])
        services[name]={"incidents":incidents,"open_since":started,
                        "mttr":sum(x["duration"] for x in incidents)/len(incidents) if incidents else None,
                        "p95_latency_ms":latencies[ceil(.95*len(latencies))-1] if latencies else None}
    return {"services":services}
