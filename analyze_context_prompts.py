#!/usr/bin/env python3
"""
Compare context prompt results vs original (no prompt) results.
Excludes Japanese files (outlier WER scores).
"""

import json

def load_results(filename):
    with open(f"results/{filename}", "r") as f:
        return json.load(f)

def filter_non_japanese(transcriptions):
    """Exclude Japanese files and any errors"""
    return [t for t in transcriptions
            if "error" not in t and not t["file"].startswith("japanese_")]

def avg_wer(transcriptions, metric="wer_raw"):
    vals = [t[metric] for t in transcriptions]
    return sum(vals) / len(vals) if vals else 0

def per_file_comparison(original, context, metric="wer_raw"):
    """Compare WER per file between original and context prompt results"""
    orig_by_file = {t["file"]: t for t in original}
    ctx_by_file = {t["file"]: t for t in context}

    comparisons = []
    for filename in sorted(orig_by_file.keys()):
        if filename.startswith("japanese_"):
            continue
        if filename not in ctx_by_file:
            continue
        orig_wer = orig_by_file[filename][metric]
        ctx_wer = ctx_by_file[filename][metric]
        diff = ctx_wer - orig_wer
        comparisons.append({
            "file": filename,
            "original": orig_wer,
            "context": ctx_wer,
            "diff": diff,
            "improved": diff < 0
        })
    return comparisons

platforms = [
    ("openai_original.json", "openai_context_prompt.json", "OpenAI"),
    ("groq_original.json", "groq_context_prompt.json", "Groq"),
    ("mistral_original.json", "mistral_context_prompt.json", "Mistral"),
]

print("=" * 90)
print("CONTEXT PROMPT IMPACT ON TRANSCRIPTION ACCURACY")
print("(Excluding Japanese - 14 files per platform)")
print("=" * 90)

# Summary table
print(f"\n{'Platform':<12} {'Metric':<12} {'Original':>10} {'+ Context':>10} {'Diff':>10} {'Verdict':>12}")
print("-" * 66)

for orig_file, ctx_file, name in platforms:
    orig = load_results(orig_file)
    ctx = load_results(ctx_file)

    orig_filtered = filter_non_japanese(orig["transcriptions"])
    ctx_filtered = filter_non_japanese(ctx["transcriptions"])

    for metric, label in [("wer_normalized", "WER (norm)"), ("wer_raw", "WER (raw)")]:
        orig_avg = avg_wer(orig_filtered, metric)
        ctx_avg = avg_wer(ctx_filtered, metric)
        diff = ctx_avg - orig_avg

        if abs(diff) < 0.5:
            verdict = "No effect"
        elif diff < 0:
            verdict = "Improved"
        else:
            verdict = "WORSE"

        print(f"{name:<12} {label:<12} {orig_avg:>9.2f}% {ctx_avg:>9.2f}% {diff:>+9.2f}% {verdict:>12}")

# Per-file detail
print(f"\n\n{'=' * 90}")
print("PER-FILE COMPARISON (WER raw %)")
print(f"{'=' * 90}")

for orig_file, ctx_file, name in platforms:
    orig = load_results(orig_file)
    ctx = load_results(ctx_file)

    orig_filtered = filter_non_japanese(orig["transcriptions"])
    ctx_filtered = filter_non_japanese(ctx["transcriptions"])

    comparisons = per_file_comparison(orig["transcriptions"], ctx["transcriptions"])

    print(f"\n--- {name} ---")
    print(f"{'File':<28} {'Original':>10} {'+ Context':>10} {'Diff':>10}")
    print("-" * 58)

    improved = 0
    worse = 0
    same = 0

    for c in comparisons:
        marker = ""
        if c["diff"] < -0.5:
            marker = " better"
            improved += 1
        elif c["diff"] > 0.5:
            marker = " WORSE"
            worse += 1
        else:
            same += 1

        print(f"{c['file']:<28} {c['original']:>9.2f}% {c['context']:>9.2f}% {c['diff']:>+9.2f}%{marker}")

    print(f"\nImproved: {improved}, Worse: {worse}, No change: {same}")

# Markdown table for the article
print(f"\n\n{'=' * 90}")
print("MARKDOWN TABLE FOR ARTICLE")
print(f"{'=' * 90}\n")

print("| Platform | WER Without Prompt | WER With Prompt | Change | Verdict |")
print("|----------|-------------------|-----------------|--------|---------|")

for orig_file, ctx_file, name in platforms:
    orig = load_results(orig_file)
    ctx = load_results(ctx_file)

    orig_filtered = filter_non_japanese(orig["transcriptions"])
    ctx_filtered = filter_non_japanese(ctx["transcriptions"])

    orig_avg = avg_wer(orig_filtered, "wer_raw")
    ctx_avg = avg_wer(ctx_filtered, "wer_raw")
    diff = ctx_avg - orig_avg

    if abs(diff) < 0.5:
        verdict = "No effect"
    elif diff < 0:
        verdict = "Improved"
    else:
        verdict = "Worse"

    print(f"| {name} | {orig_avg:.2f}% | {ctx_avg:.2f}% | {diff:+.2f}% | {verdict} |")
