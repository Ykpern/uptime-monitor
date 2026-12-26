# Service Uptime Monitor

[![Tests](https://github.com/Ykpern/uptime-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/uptime-monitor/actions/workflows/tests.yml)

Availability percentages conceal useful operational detail. The goal of this monitor is to connect health observations with outage duration and latency rather than reporting only a green or red state.

## How it works

The probe supports bounded HTTP checks, while the supplied report scenario replays already-recorded status and timing values. The independent incident analyzer groups events by service, opens and closes downtime windows and calculates mean recovery time and successful-check p95 latency.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/uptime-monitor.git
cd uptime-monitor
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

With the loopback workbench running on port 8000, probe that local service three times. This command performs actual local HTTP requests, unlike the recorded scenario.

```sh
python http_probe.py http://127.0.0.1:8000 --checks 3 --interval 1
```

## Input and sample results

`checks` has URL/service ID, numeric time, up/down status and latency; `target_percent` is the sample availability target.

| Field | Shape in the fixture |
| --- | --- |
| `target_percent` | integer |
| `checks` | array (5 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "target_percent": 90,
  "checks": [
    {
      "url": "api",
      "time": 1,
      "up": true,
      "latency_ms": 20
    },
    {
      "url": "api",
      "time": 2,
      "up": false,
      "latency_ms": 100
    },
    {
      "url": "api",
      "time": 3,
      "up": false,
      "latency_ms": 100
    },
    {
      "url": "api",
      "time": 4,
      "up": true,
      "latency_ms": 30
    },
    {
      "url": "db",
      "time": 1,
      "up": true,
      "latency_ms": 10
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `breached` | Services below the target | `["api"]` |
| `engineering_analysis.services.api.mttr` | Sample API mean recovery interval | `2.0` |
| `engineering_analysis.services.api.p95_latency_ms` | Successful-check latency percentile | `30` |

The `engineering_analysis` section comes from `incident_windows.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change a failed check to successful and inspect the recovery interval and SLA result.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`http_probe.py`](http_probe.py) | Aggregate SLA observations. |
| [`availability_report.py`](availability_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`incident_windows.py`](incident_windows.py) | Segment downtime windows. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Aggregate availability and a mocked successful HTTP probe.

The scenario and `incident_windows.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_incident_windows.py`](test_incident_windows.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['services']['api']['mttr'], 2)
self.assertEqual(report['services']['api']['p95_latency_ms'], 30)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_http_probe.py
python test_availability_report.py
python test_server.py
python test_incident_windows.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Sampling does not prove exact real-world downtime; the example uses supplied observations rather than an always-on monitoring service.

A natural next step would be to add scheduling, durable history and alert deduplication for authorized endpoints.
