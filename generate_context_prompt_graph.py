#!/usr/bin/env python3
"""
Generate a comparison graph for context prompt impact on WER.
Matches the style of the existing analysis graphs.
"""

import json
import statistics
import matplotlib.pyplot as plt
import numpy as np

plt.style.use('seaborn-v0_8-darkgrid')

RESULTS_DIR = "results"
OUTPUT_DIR = "analysis_output"

PLATFORM_NAMES = {
    "openai": "OpenAI",
    "groq": "Groq",
    "mistral": "Mistral"
}

COLORS = {'openai': '#2ecc71', 'groq': '#e74c3c', 'mistral': '#3498db'}


def load_results(filename):
    with open(f"{RESULTS_DIR}/{filename}", "r") as f:
        return json.load(f)


def filter_non_japanese(transcriptions):
    return [t for t in transcriptions if "error" not in t and not t["file"].startswith("japanese_")]


def avg_wer(transcriptions, metric="wer_raw"):
    vals = [t[metric] for t in transcriptions]
    return sum(vals) / len(vals) if vals else 0


def per_file_data(original, context, metric="wer_raw"):
    """Get per-file WER comparison."""
    orig_by_file = {t["file"]: t[metric] for t in original if not t["file"].startswith("japanese_") and "error" not in t}
    ctx_by_file = {t["file"]: t[metric] for t in context if not t["file"].startswith("japanese_") and "error" not in t}

    files = sorted(set(orig_by_file.keys()) & set(ctx_by_file.keys()))
    return files, [orig_by_file[f] for f in files], [ctx_by_file[f] for f in files]


platforms = [
    ("openai_original.json", "openai_context_prompt.json", "openai"),
    ("groq_original.json", "groq_context_prompt.json", "groq"),
    ("mistral_original.json", "mistral_context_prompt.json", "mistral"),
]

# Graph: Grouped bar chart - WER with vs without context prompts
fig, ax = plt.subplots(figsize=(10, 6))

x = np.arange(3)
width = 0.3

original_wers = []
context_wers = []
platform_labels = []

for orig_file, ctx_file, platform in platforms:
    orig = load_results(orig_file)
    ctx = load_results(ctx_file)

    orig_filtered = filter_non_japanese(orig["transcriptions"])
    ctx_filtered = filter_non_japanese(ctx["transcriptions"])

    original_wers.append(avg_wer(orig_filtered, "wer_raw"))
    context_wers.append(avg_wer(ctx_filtered, "wer_raw"))
    platform_labels.append(PLATFORM_NAMES[platform])

# Bars
bars1 = ax.bar(x - width/2, original_wers, width,
               color=[COLORS[p[2]] for p in platforms], alpha=0.5, edgecolor='black', linewidth=1.5)
bars2 = ax.bar(x + width/2, context_wers, width,
               color=[COLORS[p[2]] for p in platforms], alpha=0.9, edgecolor='black', linewidth=1.5)

# Value labels on bars
for bar, val in zip(bars1, original_wers):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.05,
            f'{val:.2f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

for bar, val in zip(bars2, context_wers):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.05,
            f'{val:.2f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax.set_ylabel('Word Error Rate (%)', fontsize=12, fontweight='bold')
ax.set_title('Context Prompting Impact on Transcription Accuracy\n(14 audio files across 4 languages)', fontsize=13, fontweight='bold', pad=15)
ax.set_xticks(x)
ax.set_xticklabels(platform_labels, fontsize=11, fontweight='bold')
ax.set_ylim(0, max(original_wers) * 1.4)

# Legend with per-platform colors and light/dark for without/with
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='gray', alpha=0.5, edgecolor='black', label='Without Context'),
    Patch(facecolor='gray', alpha=0.9, edgecolor='black', label='With Context'),
]
ax.legend(handles=legend_elements, fontsize=10, framealpha=0.9)
ax.grid(True, alpha=0.3, axis='y', linestyle='--')

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/graph_7_context_prompt_impact.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"Generated: {OUTPUT_DIR}/graph_7_context_prompt_impact.png")


# Graph 2: Per-file detail showing where context prompts helped most
fig, axes = plt.subplots(3, 1, figsize=(14, 12), sharex=True)

for idx, (orig_file, ctx_file, platform) in enumerate(platforms):
    ax = axes[idx]
    orig = load_results(orig_file)
    ctx = load_results(ctx_file)

    files, orig_wers_list, ctx_wers_list = per_file_data(
        orig["transcriptions"], ctx["transcriptions"])

    # Shorten filenames
    short_names = [f.replace('.wav', '').replace('_', ' ').title() for f in files]

    x_files = np.arange(len(files))
    w = 0.35

    ax.bar(x_files - w/2, orig_wers_list, w, label='Without Context',
           color=COLORS[platform], alpha=0.4, edgecolor='black', linewidth=0.8)
    ax.bar(x_files + w/2, ctx_wers_list, w, label='With Context',
           color=COLORS[platform], alpha=0.9, edgecolor='black', linewidth=0.8)

    ax.set_ylabel('WER (%)', fontsize=10, fontweight='bold')
    ax.set_title(f'{PLATFORM_NAMES[platform]}', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9, loc='upper right')
    ax.grid(True, alpha=0.3, axis='y', linestyle='--')

    if idx == 2:
        ax.set_xticks(x_files)
        ax.set_xticklabels(short_names, rotation=45, ha='right', fontsize=8)

fig.suptitle('Context Prompt Impact: Per-File WER Comparison\n(14 files across 4 languages)',
             fontsize=14, fontweight='bold', y=1.02)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/graph_8_context_prompt_per_file.png", dpi=300, bbox_inches='tight')
plt.close()
print(f"Generated: {OUTPUT_DIR}/graph_8_context_prompt_per_file.png")
