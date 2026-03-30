from __future__ import annotations

import argparse
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


CANDIDATE_ID_PATHS = [
    ("id",),
    ("sample_id",),
    ("metadata", "id"),
    ("metadata", "sample_id"),
    ("metadata", "source_id"),
    ("metadata", "original_id"),
    ("metadata", "uuid"),
]


def get_by_path(obj, path):
    cur = obj
    for key in path:
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return None
    return cur


def load_dataset(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_summaries(eval_zip_path: Path):
    with zipfile.ZipFile(eval_zip_path, "r") as z:
        with z.open("summaries.json") as f:
            return json.load(f)


def extract_candidate_ids(dataset):
    path_to_ids = defaultdict(list)

    for item in dataset:
        if not isinstance(item, dict):
            continue
        for path in CANDIDATE_ID_PATHS:
            value = get_by_path(item, path)
            if isinstance(value, str):
                path_to_ids[".".join(path)].append(value)

    return path_to_ids


def try_match(summary_id: str, dataset_ids: set[str], mode: str):
    if mode == "exact":
        return summary_id if summary_id in dataset_ids else None

    if mode == "strip_one":
        if ":" in summary_id:
            candidate = summary_id.rsplit(":", 1)[0]
            return candidate if candidate in dataset_ids else None
        return None

    if mode == "strip_two":
        current = summary_id
        for _ in range(2):
            if ":" in current:
                current = current.rsplit(":", 1)[0]
        return current if current in dataset_ids else None

    if mode == "strip_until_match":
        current = summary_id
        while ":" in current:
            current = current.rsplit(":", 1)[0]
            if current in dataset_ids:
                return current
        return None

    if mode == "prefix_dataset_in_summary":
        # find any dataset id that is a prefix of summary id followed by colon
        for did in dataset_ids:
            if summary_id == did or summary_id.startswith(did + ":"):
                return did
        return None

    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--eval-log", type=Path, required=True)
    args = parser.parse_args()

    dataset = load_dataset(args.dataset)
    summaries = load_summaries(args.eval_log)

    print("===== DATASET OVERVIEW =====")
    print("dataset top type:", type(dataset).__name__)
    if isinstance(dataset, list):
        print("dataset length:", len(dataset))
        if dataset and isinstance(dataset[0], dict):
            print("first item keys:", list(dataset[0].keys()))
    else:
        print("dataset is not a list; inspect manually.")
        return

    print("\n===== CANDIDATE ID FIELDS IN DATASET =====")
    path_to_ids = extract_candidate_ids(dataset)
    if not path_to_ids:
        print("No candidate id fields found in common locations.")
        return

    for field, ids in path_to_ids.items():
        print(f"{field}: count={len(ids)}")
        print("  first 5:", ids[:5])

    summary_ids = [s.get("id") for s in summaries if isinstance(s, dict) and s.get("id")]
    print("\n===== EVAL SUMMARY IDS =====")
    print("summary count:", len(summary_ids))
    print("first 10 summary ids:")
    for sid in summary_ids[:10]:
        print(" ", sid)

    print("\n===== MATCHING EXPERIMENTS =====")
    modes = ["exact", "strip_one", "strip_two", "strip_until_match"]

    best_result = None

    for field, ids in path_to_ids.items():
        dataset_id_set = set(ids)

        for mode in modes:
            matched = 0
            examples = []

            for sid in summary_ids:
                m = try_match(sid, dataset_id_set, mode)
                if m is not None:
                    matched += 1
                    if len(examples) < 5:
                        examples.append((sid, m))

            print(f"[field={field}] [mode={mode}] matched={matched}/{len(summary_ids)}")
            if examples:
                print("  examples:")
                for sid, m in examples:
                    print(f"    {sid} -> {m}")

            if best_result is None or matched > best_result["matched"]:
                best_result = {
                    "field": field,
                    "mode": mode,
                    "matched": matched,
                    "examples": examples,
                }

    print("\n===== BEST RESULT =====")
    print(best_result)


if __name__ == "__main__":
    main()