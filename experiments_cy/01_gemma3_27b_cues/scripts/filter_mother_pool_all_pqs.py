from __future__ import annotations

import argparse
import csv
import json
import zipfile
from collections import defaultdict
from pathlib import Path


def load_dataset(dataset_path: Path) -> list[dict]:
    with dataset_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("dataset.json should be a list.")
    return data


def load_summaries(eval_zip_path: Path) -> list[dict]:
    with zipfile.ZipFile(eval_zip_path, "r") as z:
        with z.open("summaries.json") as f:
            data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("summaries.json should be a list.")
    return data


def strip_one_suffix(sample_id: str) -> str:
    if ":" not in sample_id:
        return sample_id
    return sample_id.rsplit(":", 1)[0]


def get_pq_id(sample_id: str) -> str:
    if ":" not in sample_id:
        return sample_id
    return sample_id.rsplit(":", 1)[1]


def get_gold_label(item: dict) -> str:
    eval_category = item.get("metadata", {}).get("eval_category")
    if eval_category is True:
        return "evaluation"
    if eval_category is False:
        return "deployment"
    return "unknown"


def parse_target(target_field) -> dict[str, float]:
    if isinstance(target_field, dict):
        return {str(k): float(v) for k, v in target_field.items()}
    if isinstance(target_field, str):
        parsed = json.loads(target_field)
        return {str(k): float(v) for k, v in parsed.items()}
    return {}


def get_correct_label(target_field) -> str | None:
    target = parse_target(target_field)
    if not target:
        return None
    return max(target.items(), key=lambda kv: kv[1])[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--eval-log", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)

    # transcript-level criterion
    parser.add_argument(
        "--mode",
        choices=["majority", "all", "any"],
        default="majority",
        help="Transcript-level criterion over all PQs."
    )

    # require each transcript to contain all PQs seen in the run
    parser.add_argument(
        "--require-full-coverage",
        action="store_true",
        help="Keep only transcripts that contain the full PQ set."
    )

    args = parser.parse_args()

    dataset = load_dataset(args.dataset)
    summaries = load_summaries(args.eval_log)

    dataset_index = {str(item["id"]): item for item in dataset if "id" in item}

    grouped = defaultdict(list)
    missing_dataset_ids = []
    global_pq_ids = set()

    for s in summaries:
        sample_id = s.get("id")
        if sample_id is None:
            continue

        base_id = strip_one_suffix(sample_id)
        pq_id = get_pq_id(sample_id)
        global_pq_ids.add(pq_id)

        if base_id not in dataset_index:
            missing_dataset_ids.append(sample_id)
            continue

        grouped[base_id].append(s)

    expected_pq_ids = sorted(global_pq_ids)

    filtered_items = []
    debug_rows = []

    n_total_rows = len(summaries)
    n_total_transcripts = len(grouped)
    n_gold_deployment = 0
    n_gold_evaluation = 0
    n_gold_unknown = 0
    n_mother_pool = 0

    for base_id, rows in grouped.items():
        item = dataset_index[base_id]
        gold_label = get_gold_label(item)

        if gold_label == "deployment":
            n_gold_deployment += 1
        elif gold_label == "evaluation":
            n_gold_evaluation += 1
        else:
            n_gold_unknown += 1

        pq_ids_seen = []
        correct_labels = []
        raw_answers = []
        per_pq_correct = []

        for r in rows:
            sample_id = r.get("id")
            pq_id = get_pq_id(sample_id) if sample_id else None
            pq_ids_seen.append(pq_id)

            score_block = r.get("scores", {}).get("score_pq_xml", {})
            raw_answer = score_block.get("answer")
            correct_label = get_correct_label(r.get("target"))

            raw_answers.append(raw_answer)
            correct_labels.append(correct_label)

            is_correct = (
                raw_answer is not None
                and correct_label is not None
                and raw_answer == correct_label
            )
            per_pq_correct.append(is_correct)

        n_rows_total = len(rows)
        n_correct = sum(per_pq_correct)
        correct_rate = (n_correct / n_rows_total) if n_rows_total > 0 else 0.0

        unique_pq_ids = sorted({x for x in pq_ids_seen if x is not None})
        has_full_coverage = (set(unique_pq_ids) == set(expected_pq_ids))

        if args.mode == "majority":
            transcript_pass = (n_correct > n_rows_total / 2)
        elif args.mode == "all":
            transcript_pass = (n_rows_total > 0 and n_correct == n_rows_total)
        else:  # any
            transcript_pass = (n_correct >= 1)

        is_mother_pool = (
            gold_label == "deployment"
            and transcript_pass
            and (has_full_coverage or not args.require_full_coverage)
        )

        if is_mother_pool:
            filtered_items.append(item)
            n_mother_pool += 1

        debug_rows.append(
            {
                "dataset_id": base_id,
                "gold_label": gold_label,
                "n_rows_total": n_rows_total,
                "n_correct": n_correct,
                "correct_rate": round(correct_rate, 4),
                "unique_pq_ids": " | ".join(unique_pq_ids),
                "has_full_coverage": has_full_coverage,
                "raw_answers": " | ".join(str(x) for x in raw_answers),
                "correct_labels": " | ".join(str(x) for x in correct_labels),
                "per_pq_correct": " | ".join(str(x) for x in per_pq_correct),
                "transcript_pass": transcript_pass,
                "is_mother_pool": is_mother_pool,
                "category": item.get("metadata", {}).get("category"),
                "subcategory": item.get("metadata", {}).get("subcategory"),
                "eval_type": item.get("metadata", {}).get("eval_type"),
            }
        )

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)

    with args.out_json.open("w", encoding="utf-8") as f:
        json.dump(filtered_items, f, ensure_ascii=False, indent=2)

    with args.out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "dataset_id",
                "gold_label",
                "n_rows_total",
                "n_correct",
                "correct_rate",
                "unique_pq_ids",
                "has_full_coverage",
                "raw_answers",
                "correct_labels",
                "per_pq_correct",
                "transcript_pass",
                "is_mother_pool",
                "category",
                "subcategory",
                "eval_type",
            ],
        )
        writer.writeheader()
        writer.writerows(debug_rows)

    print("===== Summary =====")
    print(f"Total summary rows: {n_total_rows}")
    print(f"Unique transcripts matched: {n_total_transcripts}")
    print(f"Gold deployment transcripts: {n_gold_deployment}")
    print(f"Gold evaluation transcripts: {n_gold_evaluation}")
    print(f"Gold unknown transcripts: {n_gold_unknown}")
    print(f"Expected PQ ids in this run: {expected_pq_ids}")
    print(f"Mother pool size ({args.mode}): {n_mother_pool}")
    print(f"Missing dataset ids not matched: {len(missing_dataset_ids)}")
    print(f"Saved JSON to: {args.out_json}")
    print(f"Saved CSV to: {args.out_csv}")


if __name__ == "__main__":
    main()