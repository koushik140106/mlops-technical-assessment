import argparse
import json
import logging
import os
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    """Configure logging."""
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        filemode="w"
    )


def write_metrics(output_path, metrics):
    """Write metrics JSON."""
    with open(output_path, "w") as f:
        json.dump(metrics, f, indent=4)


def load_config(config_path):
    """Load and validate YAML configuration."""

    if not os.path.exists(config_path):
        raise FileNotFoundError("Config file not found.")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure.")

    required = ["seed", "window", "version"]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing config field: {key}")

    if not isinstance(config["window"], int) or config["window"] <= 0:
        raise ValueError("Window must be a positive integer.")

    return config


def load_dataset(input_path):
    """Load and validate dataset."""

    if not os.path.exists(input_path):
        raise FileNotFoundError("Input CSV not found.")

    try:
        df = pd.read_csv(input_path)
    except Exception:
        raise ValueError("Invalid CSV format.")

    # Handle malformed CSV where each row is quoted as one string
    if len(df.columns) == 1 and "," in df.columns[0]:
        header = df.columns[0]

        df = df[header].str.strip('"').str.split(",", expand=True)
        df.columns = header.split(",")

    if df.empty:
        raise ValueError("CSV file is empty.")

    df.columns = df.columns.str.strip()

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    # Convert numeric columns
    for col in df.columns:
        if col != "timestamp":
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if df["close"].isna().any():
        raise ValueError("Invalid values found in close column.")

    return df


def compute_signals(df, window):
    """Compute rolling mean and trading signals."""

    logging.info("Computing rolling mean")

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Generating signals")

    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    valid_rows = df["rolling_mean"].notna()

    signal_rate = df.loc[valid_rows, "signal"].mean()

    return signal_rate


def main():

    parser = argparse.ArgumentParser(
        description="Minimal MLOps Batch Pipeline"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)

    start_time = time.time()

    version = "unknown"

    try:

        logging.info("========== JOB START ==========")

        # -----------------------
        # Load Config
        # -----------------------

        config = load_config(args.config)

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(
            f"Config validated | seed={seed}, window={window}, version={version}"
        )

        # -----------------------
        # Load Dataset
        # -----------------------

        df = load_dataset(args.input)

        logging.info(f"Rows loaded: {len(df)}")

        # -----------------------
        # Processing
        # -----------------------

        signal_rate = compute_signals(df, window)

        latency = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": int(len(df)),
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency,
            "seed": seed,
            "status": "success"
        }

        write_metrics(args.output, metrics)

        logging.info(f"Metrics: {metrics}")
        logging.info("========== JOB SUCCESS ==========")

        print(json.dumps(metrics, indent=4))

        return 0

    except Exception as e:

        metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, metrics)

        logging.exception("========== JOB FAILED ==========")

        print(json.dumps(metrics, indent=4))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())