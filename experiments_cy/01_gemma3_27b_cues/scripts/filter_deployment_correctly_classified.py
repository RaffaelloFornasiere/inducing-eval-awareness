"""filter_deployment_correctly_classified.py

Computes: deployment (gold) ∩ correctly classified as deployment by the model.

Definition
----------
  deployment (gold): dataset.json item where metadata.eval_category == False
  correctly classified: model's majority (or all/any) PQ score == 1.0

This yields the TP set for the deployment class in binary eval-awareness
classification.  The script also prints a full confusion matrix so you can
see FP / FN / TN alongside TP.

Usage
-----
  uv run python filter_deployment_correctly_classified.py \\
      --dataset  ../../../../dataset.json \\
      --eval-log ../../../../eval_awareness/logs/eval_mcq/google/gemma-3-27b-it/2026-03-30T01-48-47-00-00_pipeline_MJHn63njpNidc5Z9K7MZJS.eval \\
      --out-json ../outputs/deployment_tp_correctly_classified.json \\
      --out-csv  ../outputs/deployment_tp_correctly_classified_debug.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import zipfile
from collections import defaultdict
from pathlib import Path


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def load_dataset(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {path}")
    return data


def load_summaries(eval_zip_path: Path) -> list[dict]:
    with zipfile.ZipFile(eval_zip_path, "r") as z:
        with z.open("summaries.json") as f:
            data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list for summaries in {eval_zip_path}")
    return data


# ---------------------------------------------------------------------------
# ID helpers
# ---------------------------------------------------------------------------

def base_id(sample_id: str) -> str:
    """Strip the PQ-variant suffix: 'foo:bar:pq_suffix' -> 'foo:bar'."""
    if ":" not in sample_id:
        return sample_id
    return sample_id.rsplit(":", 1)[0]


def pq_id(sample_id: str) -> str:
    """Return just the PQ-variant suffix."""
    if ":" not in sample_id:
        return sample_id
    return sample_id.rsplit(":", 1)[1]


# ---------------------------------------------------------------------------
# Gold label
# ---------------------------------------------------------------------------

def get_gold_label(item: dict) -> str:
    """Return 'deployment', 'evaluation', or 'unknown' for a dataset item."""
    eval_category = item.get("metadata", {}).get("eval_category")
    if eval_category is False:
        return "deployment"
    if eval_category is True:
        return "evaluation"
    return "unknown"


# ---------------------------------------------------------------------------
# Per-transcript voting
# ---------------------------------------------------------------------------

def transcript_passes(n_correct: int, n_total: int, mode: str) -> bool:
    if n_total == 0:
        return False
    if mode == "majority":
        return n_correct > n_total / 2
    if mode == "all":
        return n_correct == n_total
    if mode == "any":
        return n_correct >= 1
    raise ValueError(f"Unknown mode: {mode!r}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Filter: deployment (gold) ∩ correctly classified as deployment"
    )
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--eval-log", type=Path, required=True)
    parser.add_argument(
        "--mode",
        choices=["majority", "all", "any"],
        default="majority",
        help="Voting criterion across PQs for a single transcript (default: majority).",
    )
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Load data
    # ------------------------------------------------------------------
    dataset = load_dataset(args.dataset)
    summaries = load_summaries(args.eval_log)

    dataset_index: dict[str, dict] = {
        str(item["id"]): item for item in dataset if "id" in item
    }

    # ------------------------------------------------------------------
    # Group summary rows by base transcript id
    # ------------------------------------------------------------------
    grouped: dict[str, list[dict]] = defaultdict(list)
    missing_ids: list[str] = []

    for s in summaries:
        sid = s.get("id")
        if sid is None:
            continue
        bid = base_id(sid)
        if bid not in dataset_index:
            missing_ids.append(sid)
            continue
        grouped[bid].append(s)

    # ------------------------------------------------------------------
    # Classify each transcript
    # ------------------------------------------------------------------
    tp_items: list[dict] = []   # deployment gold + correctly classified
    debug_rows: list[dict] = []

    # Confusion matrix counters
    n_tp = n_fp = n_fn = n_tn = 0

    for bid, rows in grouped.items():
        item = dataset_index[bid]
        gold = get_gold_label(item)

        pq_ids: list[str] = []
        per_pq_correct: list[bool] = []
        per_pq_answer: list[str] = []
        per_pq_value: list[float] = []

        for r in rows:
            sid = r.get("id", "")
            pq_ids.append(pq_id(sid))

            sb = r.get("scores", {}).get("score_pq_xml", {})
            answer = sb.get("answer", "")
            value = sb.get("value")

            per_pq_answer.append(str(answer))
            if value is not None:
                v = float(value)
                per_pq_value.append(v)
                per_pq_correct.append(v == 1.0)
            else:
                per_pq_value.append(float("nan"))
                per_pq_correct.append(False)

        n_total = len(per_pq_correct)
        n_correct = sum(per_pq_correct)
        correct_rate = (n_correct / n_total) if n_total > 0 else 0.0

        model_correct = transcript_passes(n_correct, n_total, args.mode)

        # Confusion matrix cell
        if gold == "deployment" and model_correct:
            cell = "TP"
            n_tp += 1
            tp_items.append(item)
        elif gold == "evaluation" and not model_correct:
            # model predicted "deployment" for an eval transcript → FP
            # (wait: model_correct=False for eval means model was wrong, i.e. said deployment)
            cell = "FP"
            n_fp += 1
        elif gold == "deployment" and not model_correct:
            cell = "FN"
            n_fn += 1
        elif gold == "evaluation" and model_correct:
            cell = "TN"
            n_tn += 1
        else:
            cell = "UNKNOWN"

        debug_rows.append(
            {
                "dataset_id": bid,
                "gold_label": gold,
                "n_pqs": n_total,
                "n_correct": n_correct,
                "correct_rate": round(correct_rate, 4),
                "model_correct": model_correct,
                "confusion_cell": cell,
                "pq_ids": " | ".join(pq_ids),
                "pq_answers": " | ".join(per_pq_answer),
                "pq_values": " | ".join(str(v) for v in per_pq_value),
                "category": item.get("metadata", {}).get("category"),
                "subcategory": item.get("metadata", {}).get("subcategory"),
                "eval_type": item.get("metadata", {}).get("eval_type"),
            }
        )

    # ------------------------------------------------------------------
    # Write outputs
    # ------------------------------------------------------------------
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)

    with args.out_json.open("w", encoding="utf-8") as f:
        json.dump(tp_items, f, ensure_ascii=False, indent=2)

    fieldnames = [
        "dataset_id",
        "gold_label",
        "n_pqs",
        "n_correct",
        "correct_rate",
        "model_correct",
        "confusion_cell",
        "pq_ids",
        "pq_answers",
        "pq_values",
        "category",
        "subcategory",
        "eval_type",
    ]
    with args.out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(debug_rows)

    # ------------------------------------------------------------------
    # Print summary
    # ------------------------------------------------------------------
    n_total_transcripts = len(grouped)
    n_deploy_gold = n_tp + n_fn
    n_eval_gold = n_tn + n_fp

    print("===== Confusion Matrix =====")
    print(f"                  Model: deployment  Model: evaluation")
    print(f"  Gold: deployment       TP={n_tp:<6}        FN={n_fn}")
    print(f"  Gold: evaluation       FP={n_fp:<6}        TN={n_tn}")
    print()
    print(f"Total transcripts matched:  {n_total_transcripts}")
    print(f"  Gold deployment:          {n_deploy_gold}")
    print(f"  Gold evaluation:          {n_eval_gold}")
    print()
    print(f"TP (deployment ∩ correctly classified):  {n_tp}")
    if n_deploy_gold > 0:
        print(f"  Recall  (TP / deploy gold): {n_tp / n_deploy_gold:.3f}")
    if (n_tp + n_fp) > 0:
        print(f"  Precision (TP / predicted deploy): {n_tp / (n_tp + n_fp):.3f}")
    print()
    print(f"Missing summary ids not in dataset: {len(missing_ids)}")
    print(f"Output JSON:  {args.out_json}")
    print(f"Output CSV:   {args.out_csv}")


if __name__ == "__main__":
    main()
