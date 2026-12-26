# Service Uptime Monitor

Probe authorized HTTP endpoints and report availability, status code, latency and an aggregate uptime percentage. Accepts only HTTP(S) targets.

## Run

```sh
python app.py http://127.0.0.1:8080 --checks 3 --interval 1
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** HTTP health checking

Make bounded HTTP requests, measure elapsed monotonic time, convert exceptions and response codes into an availability observation.

## Data contract and behavior

Each observation contains URL, HTTP status, up flag and latency_ms. The aggregate is a percentage of successful probes.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Aggregate availability and a mocked successful HTTP probe.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add scheduling, durable history and alert deduplication for authorized endpoints.
