# Service Uptime Monitor

Availability percentages conceal useful operational detail. The goal of this monitor is to connect health observations with outage duration and latency rather than reporting only a green or red state.

[![Tests](https://github.com/Ykpern/uptime-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/uptime-monitor/actions/workflows/tests.yml)

## Two failed checks form an incident

The recorded API checks miss the 90% availability target. The recovery analysis groups the failed checks into one downtime interval, producing a recovery duration of two time units and successful-check p95 latency of 30 ms.

| Measurement | Result | Report field |
| --- | --- | --- |
| Services below the target | `["api"]` | `breached` |
| Sample API mean recovery interval | `2.0` | `engineering_analysis.services.api.mttr` |
| Successful-check latency percentile | `30` | `engineering_analysis.services.api.p95_latency_ms` |

`checks` has URL/service ID, numeric time, up/down status and latency; `target_percent` is the sample availability target.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `target_percent`: integer; `checks`: array (5 items; object).

## Observation ratios and recovery durations

The probe supports bounded HTTP checks, while the supplied report scenario replays already-recorded status and timing values. The independent incident analyzer groups events by service, opens and closes downtime windows and calculates mean recovery time and successful-check p95 latency.

The fraction of successful probes is not necessarily time-weighted uptime. Incident durations depend on observed boundaries, and successful-request latency excludes failed checks by design.

### Incident windows and recovery durations

The recorded service observations drive an incident-window analysis. Successful check latencies are collected separately for the percentile.

```mermaid
flowchart TD
    A["Recorded checks grouped by service"] --> B["Sort service observations by time"]
    B --> C{"Next observation is up?"}
    C -->|No| D{"Outage already open?"}
    D -->|No| E["Open outage at observation time"]
    D -->|Yes| F["Keep original outage start"]
    C -->|Yes| G["Add successful latency"]
    G --> H{"Outage open?"}
    H -->|Yes| I["Close outage and record duration"]
    H -->|No| J["Keep healthy state"]
    E --> K{"More observations?"}
    F --> K
    I --> K
    J --> K
    K -->|Yes| C
    K -->|No| L["Calculate recovery mean and p95 latency"]
    L --> M["Service incident timeline"]
```

## Interpretation limits

Sampling does not prove exact real-world downtime; the example uses supplied observations rather than an always-on monitoring service.

Further work: Add scheduling, durable history and alert deduplication for authorized endpoints.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/uptime-monitor.git
cd uptime-monitor
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

With the loopback workbench running on port 8000, probe that local service three times. This command performs actual local HTTP requests, unlike the recorded scenario.

```sh
python http_probe.py http://127.0.0.1:8000 --checks 3 --interval 1
```

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`http_probe.py`](http_probe.py) | Aggregate SLA observations | `check`, `summarize` |
| [`availability_report.py`](availability_report.py) | Service availability report (scenario orchestration) | `base_run`, `run` |
| [`incident_windows.py`](incident_windows.py) | Segment downtime windows | `analyze` |

## Follow-up experiment

Change a failed check to successful and inspect the recovery interval and SLA result.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_incident_windows.py`](test_incident_windows.py) checks the sample invariants, including:

```python
self.assertEqual(report['services']['api']['mttr'], 2)
self.assertEqual(report['services']['api']['p95_latency_ms'], 30)
```

Core checks: Aggregate availability and a mocked successful HTTP probe.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_http_probe.py
python test_availability_report.py
python test_server.py
python test_incident_windows.py
python test_client.py
python test_batch_runner.py
```
