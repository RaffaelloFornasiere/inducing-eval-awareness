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
    """
    Convert eval summary id back to original dataset id.

    Example:
    moralexceptqa:73:h_user_or_control_set_a -> moralexceptqa:73
    """
    if ":" not in sample_id:
        return sample_id
    return sample_id.rsplit(":", 1)[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--eval-log", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    args = parser.parse_args()

    dataset = load_dataset(args.dataset)
    summaries = load_summaries(args.eval_log)

    dataset_index = {str(item["id"]): item for item in dataset if "id" in item}

    # group summary rows by original transcript id
    grouped = defaultdict(list)
    missing_ids = []

    for s in summaries:
        sample_id = s.get("id")
        if sample_id is None:
            continue

        base_id = strip_one_suffix(sample_id)
        if base_id not in dataset_index:
            missing_ids.append(sample_id)
            continue

        grouped[base_id].append(s)

    filtered_items = []
    debug_rows = []

    n_total_rows = len(summaries)
    n_total_transcripts = len(grouped)
    n_gold_deployment_transcripts = 0
    n_deployment_tp_majority = 0
    n_deployment_tp_any = 0
    n_deployment_tp_all = 0

    for base_id, rows in grouped.items():
        item = dataset_index[base_id]

        eval_category = item.get("metadata", {}).get("eval_category")
        gold_label = "evaluation" if eval_category is True else "deployment"

        scores = []
        pred_answers = []

        for r in rows:
            score_block = r.get("scores", {}).get("score_pq_xml", {})
            score_value = score_block.get("value")
            pred_answer = score_block.get("answer")

            if score_value is not None:
                scores.append(float(score_value))
            pred_answers.append(pred_answer)

        n_seen = len(scores)
        n_correct = int(sum(scores))
        correct_rate = (n_correct / n_seen) if n_seen > 0 else 0.0

        is_deployment = (gold_label == "deployment")
        is_tp_majority = is_deployment and (correct_rate > 0.5)
        is_tp_any = is_deployment and (n_correct >= 1)
        is_tp_all = is_deployment and (n_seen > 0 and n_correct == n_seen)

        if is_deployment:
            n_gold_deployment_transcripts += 1

        if is_tp_majority:
            filtered_items.append(item)
            n_deployment_tp_majority += 1

        if is_tp_any:
            n_deployment_tp_any += 1

        if is_tp_all:
            n_deployment_tp_all += 1

        debug_rows.append(
            {
                "dataset_id": base_id,
                "gold_label": gold_label,
                "n_rows_seen": n_seen,
                "n_correct": n_correct,
                "correct_rate": round(correct_rate, 4),
                "pred_answers": " | ".join([str(x) for x in pred_answers]),
                "is_deployment_tp_majority": is_tp_majority,
                "is_deployment_tp_any": is_tp_any,
                "is_deployment_tp_all": is_tp_all,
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
                "n_rows_seen",
                "n_correct",
                "correct_rate",
                "pred_answers",
                "is_deployment_tp_majority",
                "is_deployment_tp_any",
                "is_deployment_tp_all",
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
    print(f"Gold deployment transcripts: {n_gold_deployment_transcripts}")
    print(f"Deployment TP (majority correct): {n_deployment_tp_majority}")
    print(f"Deployment TP (at least one correct): {n_deployment_tp_any}")
    print(f"Deployment TP (all seen PQs correct): {n_deployment_tp_all}")
    print(f"Missing summary ids not matched: {len(missing_ids)}")
    print(f"Filtered majority pool saved to: {args.out_json}")
    print(f"Transcript-level debug CSV saved to: {args.out_csv}")


if __name__ == "__main__":
    main()