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
