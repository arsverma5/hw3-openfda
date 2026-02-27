# Contributions: Arshia created this file

import requests
import json
import time

BASE_URL = "https://api.fda.gov/drug/event.json"

def fetch_batch(skip: int, limit: int = 100) -> list[dict]:
    """Fetch a batch of adverse event records from openFDA."""
    resp = requests.get(
        BASE_URL,
        params={
            "limit": limit,
            "skip": skip
        },
        timeout=15
    )
    resp.raise_for_status()
    return resp.json().get("results", [])

def fetch_dataset(total_records: int = 1000, batch_size: int = 100) -> list[dict]:
    all_records = []
    for skip in range(0, total_records, batch_size):
        print(f"Fetching records {skip}–{skip + batch_size}...")
        try:
            batch = fetch_batch(skip=skip, limit=batch_size)
            all_records.extend(batch)
        except requests.HTTPError as e:
            print(f"Error at skip={skip}: {e}. Stopping early.")
            break
        time.sleep(0.4)
    print(f"\nTotal records fetched: {len(all_records)}")
    return all_records

def save_dataset(records: list[dict], filepath: str = "data/fda_adverse_events.json"):
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"Saved {len(records)} records to {filepath}")

if __name__ == "__main__":
    records = fetch_dataset(total_records=1000)
    save_dataset(records)