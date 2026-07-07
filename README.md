# MLOps Technical Assessment

## Overview

This project implements a minimal MLOps-style batch pipeline in Python.

### Features

- Reads configuration from YAML
- Validates configuration and input dataset
- Computes rolling mean on the `close` column
- Generates binary trading signals
- Writes structured metrics JSON
- Produces detailed logs
- Dockerized for one-command execution

---

## Project Structure

```
.
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
└── run.log
```

---

## Install

```bash
py -m pip install -r requirements.txt
```

---

## Run Locally

```bash
py run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker Build

```bash
docker build -t mlops-task .
```

---

## Docker Run

```bash
docker run --rm mlops-task
```

---

## Example Output

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4991,
    "latency_ms": 76,
    "seed": 42,
    "status": "success"
}
```