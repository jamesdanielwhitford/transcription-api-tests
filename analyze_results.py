#!/usr/bin/env python3
"""
Analyze transcription test results and generate graphs and tables.
EXCLUDING JAPANESE DATA (outlier that skews visualizations)

Generates:
- 6 graphs (PNG files)
- 3 markdown tables
- Summary statistics
"""

import json
import os
from pathlib import Path
import statistics
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import pandas as pd
import numpy as np

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Constants
RESULTS_DIR = Path("results")
OUTPUT_DIR = Path("analysis_output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Platform pricing (per minute)
PRICING = {
    "openai": 0.006,
    "groq": 0.00067,
    "mistral": 0.003
}

PLATFORM_NAMES = {
    "openai": "OpenAI Whisper",
    "groq": "Groq Whisper Large v3 Turbo",
    "mistral": "Mistral Voxtral Mini"
}

# Language groups (EXCLUDING JAPANESE)
LANGUAGES = ["english", "spanish", "french", "german"]


def filter_japanese(transcriptions):
    """Filter out Japanese audio files."""
    return [t for t in transcriptions if not t["file"].startswith("japanese")]


def load_all_results():
    """Load all result JSON files and filter out Japanese."""
    results = {}
    for file in RESULTS_DIR.glob("*.json"):
        parts = file.stem.split("_")
        platform = parts[0]
        modification = "_".join(parts[1:])

        with open(file, 'r') as f:
            data = json.load(f)

        # Filter out Japanese
        data["transcriptions"] = filter_japanese(data["transcriptions"])

        if platform not in results:
            results[platform] = {}
        results[platform][modification] = data

    return results


def calculate_platform_averages(results, modification="original"):
    """Calculate average metrics per platform for a specific modification."""
    platform_stats = {}

    for platform, mods in results.items():
        if modification not in mods:
            continue

        data = mods[modification]
        transcriptions = data["transcriptions"]

        # Calculate averages
        wer_norm = statistics.mean([t["wer_normalized"] for t in transcriptions])
        wer_raw = statistics.mean([t["wer_raw"] for t in transcriptions])
        # Calculate speed as duration / transcription_time
        speeds = [t["duration_seconds"] / t["transcription_time_seconds"] for t in transcriptions]
        speed = statistics.mean(speeds)
        duration = sum([t["duration_seconds"] for t in transcriptions])
        cost = PRICING[platform] * (duration / 60)

        platform_stats[platform] = {
            "wer_normalized": wer_norm,
            "wer_raw": wer_raw,
            "speed": speed,
            "cost_per_min": PRICING[platform],
            "cost_per_hour": PRICING[platform] * 60,
            "total_duration": duration,
            "total_cost": cost
        }

    return platform_stats


def calculate_language_performance(results):
    """Calculate per-language WER for each platform."""
    language_stats = {lang: {} for lang in LANGUAGES}

    for platform, mods in results.items():
        data = mods["original"]
        transcriptions = data["transcriptions"]

        for lang in LANGUAGES:
            # Filter transcriptions for this language
            lang_trans = [t for t in transcriptions if t["file"].startswith(lang)]
            if lang_trans:
                avg_wer = statistics.mean([t["wer_normalized"] for t in lang_trans])
                language_stats[lang][platform] = avg_wer

    return language_stats


def calculate_optimization_impact(results):
    """Calculate impact of each optimization technique."""
    optimization_data = []

    modifications = ["original", "context_prompt", "2x_speed", "silence_removed", "2x_speed_silence_removed"]
    mod_labels = {
        "original": "Original",
        "context_prompt": "Context Prompt",
        "2x_speed": "2x Speed",
        "silence_removed": "Silence Removed",
        "2x_speed_silence_removed": "Combined"
    }

    for platform, mods in results.items():
        original_data = mods["original"]
        original_duration = sum([t["duration_seconds"] for t in original_data["transcriptions"]])
        original_cost = PRICING[platform] * (original_duration / 60)
        original_wer = statistics.mean([t["wer_normalized"] for t in original_data["transcriptions"]])
        original_speeds = [t["duration_seconds"] / t["transcription_time_seconds"] for t in original_data["transcriptions"]]
        original_speed = statistics.mean(original_speeds)

        for mod in modifications:
            if mod not in mods:
                continue

            data = mods[mod]
            transcriptions = data["transcriptions"]

            duration = sum([t["duration_seconds"] for t in transcriptions])
            cost = PRICING[platform] * (duration / 60)
            wer = statistics.mean([t["wer_normalized"] for t in transcriptions])
            speeds = [t["duration_seconds"] / t["transcription_time_seconds"] for t in transcriptions]
            speed = statistics.mean(speeds)

            cost_savings = ((original_cost - cost) / original_cost) * 100 if mod != "original" else 0
            wer_increase = wer - original_wer if mod != "original" else 0

            optimization_data.append({
                "platform": platform,
                "modification": mod_labels[mod],
                "wer_normalized": wer,
                "wer_increase": wer_increase,
                "cost_per_min": PRICING[platform],
                "cost_savings_pct": cost_savings,
                "speed": speed,
                "worth_it": "✓ Yes" if (cost_savings > 20 and wer_increase < 2) or (wer_increase < -1) else "✗ No" if mod != "original" else "baseline"
            })

    return optimization_data


def calculate_cost_by_duration(results):
    """Calculate cost for different audio durations."""
    durations = [5, 10, 15, 20, 25, 30, 60, 120, 180, 300, 600, 1800, 3600]  # seconds
    cost_data = []

    for platform in results.keys():
        for duration in durations:
            cost = PRICING[platform] * (duration / 60)
            cost_data.append({
                "platform": platform,
                "duration_seconds": duration,
                "duration_minutes": duration / 60,
                "cost_dollars": cost,
                "cost_cents": cost * 100
            })

    return cost_data


# ============================================================================
# GRAPH GENERATION
# ============================================================================

def generate_graph_1_platform_comparison(platform_stats):
    """Graph 1: Three-panel bar chart - Platform comparison."""
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 5))

    platforms = ["openai", "groq", "mistral"]
    platform_labels = [PLATFORM_NAMES[p].split()[0] for p in platforms]  # Just first word
    colors = {'openai': '#2ecc71', 'groq': '#e74c3c', 'mistral': '#3498db'}  # Green, Red, Blue
    bar_colors = [colors[p] for p in platforms]

    # Extract data
    accuracies = [100 - platform_stats[p]["wer_normalized"] for p in platforms]
    costs = [platform_stats[p]["cost_per_hour"] for p in platforms]
    speeds = [platform_stats[p]["speed"] for p in platforms]

    x = np.arange(len(platforms))

    # Panel 1: Accuracy
    bars1 = ax1.bar(x, accuracies, color=bar_colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax1.set_ylabel('Accuracy (%)', fontsize=11, fontweight='bold')
    ax1.set_title('Accuracy', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(platform_labels, fontsize=10, fontweight='bold')
    ax1.set_ylim(80, 88)
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--')

    for bar, acc in zip(bars1, accuracies):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{acc:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # Panel 2: Cost per Hour
    bars2 = ax2.bar(x, costs, color=bar_colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax2.set_ylabel('Cost per Hour (USD)', fontsize=11, fontweight='bold')
    ax2.set_title('Cost per Hour', fontsize=12, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(platform_labels, fontsize=10, fontweight='bold')
    ax2.set_ylim(0, 0.4)
    ax2.grid(True, alpha=0.3, axis='y', linestyle='--')

    for bar, cost in zip(bars2, costs):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'${cost:.2f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # Panel 3: Speed
    bars3 = ax3.bar(x, speeds, color=bar_colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax3.set_ylabel('Speed (× real-time)', fontsize=11, fontweight='bold')
    ax3.set_title('Processing Speed', fontsize=12, fontweight='bold')
    ax3.set_xticks(x)
    ax3.set_xticklabels(platform_labels, fontsize=10, fontweight='bold')
    ax3.set_ylim(0, 18)
    ax3.grid(True, alpha=0.3, axis='y', linestyle='--')

    for bar, speed in zip(bars3, speeds):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{speed:.1f}x', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # Overall title
    fig.suptitle('Platform Comparison: Accuracy, Cost, and Speed', fontsize=14, fontweight='bold', y=1.02)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "graph_1_platform_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Generated: graph_1_platform_comparison.png")


def generate_graph_2_4_optimization_impact(optimization_data):
    """Graphs 2-4: Bar charts for optimization impact per platform."""
    platforms = ["openai", "groq", "mistral"]

    for platform in platforms:
        platform_data = [d for d in optimization_data if d["platform"] == platform]

        modifications = [d["modification"] for d in platform_data]
        wer_values = [d["wer_normalized"] for d in platform_data]
        cost_savings = [100 - d["cost_savings_pct"] for d in platform_data]  # Relative cost (100% = original)

        fig, ax1 = plt.subplots(figsize=(10, 6))

        x = np.arange(len(modifications))
        width = 0.35

        # WER bars
        bars1 = ax1.bar(x - width/2, wer_values, width, label='WER (normalized)',
                       color='#e74c3c', alpha=0.8, edgecolor='black')
        ax1.set_ylabel('WER (%)', fontsize=12, fontweight='bold', color='#e74c3c')
        ax1.tick_params(axis='y', labelcolor='#e74c3c')
        ax1.set_ylim(0, max(wer_values) * 1.2)

        # Cost bars
        ax2 = ax1.twinx()
        bars2 = ax2.bar(x + width/2, cost_savings, width, label='Relative Cost',
                       color='#3498db', alpha=0.8, edgecolor='black')
        ax2.set_ylabel('Relative Cost (% of original)', fontsize=12, fontweight='bold', color='#3498db')
        ax2.tick_params(axis='y', labelcolor='#3498db')
        ax2.set_ylim(0, 120)

        # Labels
        ax1.set_xlabel('Audio Modification', fontsize=12, fontweight='bold')
        ax1.set_title(f'{PLATFORM_NAMES[platform]} - Optimization Impact',
                     fontsize=14, fontweight='bold', pad=20)
        ax1.set_xticks(x)
        ax1.set_xticklabels(modifications, rotation=15, ha='right')

        # Combined legend
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', framealpha=0.9)

        ax1.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / f"graph_{2 + platforms.index(platform)}_optimization_{platform}.png",
                   dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✓ Generated: graph_{2 + platforms.index(platform)}_optimization_{platform}.png")


def generate_graph_5_language_heatmap(language_stats):
    """Graph 5: Heatmap of language performance."""
    languages = list(language_stats.keys())
    platforms = ["openai", "groq", "mistral"]

    # Create matrix
    data = []
    for lang in languages:
        row = [language_stats[lang].get(platform, np.nan) for platform in platforms]
        data.append(row)

    df = pd.DataFrame(data, index=[l.capitalize() for l in languages],
                     columns=[PLATFORM_NAMES[p] for p in platforms])

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(df, annot=True, fmt='.2f', cmap='RdYlGn_r',
               cbar_kws={'label': 'WER (%)'}, linewidths=1, linecolor='black',
               vmin=0, vmax=df.max().max() * 1.1, ax=ax)

    ax.set_title('Language Performance by Platform (WER %)',
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Platform', fontsize=12, fontweight='bold')
    ax.set_ylabel('Language', fontsize=12, fontweight='bold')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "graph_5_language_heatmap.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Generated: graph_5_language_heatmap.png")


def generate_graph_6_cost_by_duration(cost_data):
    """Graph 6: Line chart - Cost by audio duration."""
    df = pd.DataFrame(cost_data)

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = {'openai': '#2ecc71', 'groq': '#e74c3c', 'mistral': '#3498db'}  # Green, Red, Blue

    for platform in ["openai", "groq", "mistral"]:
        platform_data = df[df["platform"] == platform]
        ax.plot(platform_data["duration_minutes"], platform_data["cost_cents"],
               marker='o', linewidth=2, markersize=6, label=PLATFORM_NAMES[platform],
               color=colors[platform])

    ax.set_xlabel('Audio Duration (minutes)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Cost (cents)', fontsize=12, fontweight='bold')
    ax.set_title('Transcription Cost by Audio Duration', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 60)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "graph_6_cost_by_duration.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Generated: graph_6_cost_by_duration.png")


# ============================================================================
# TABLE GENERATION
# ============================================================================

def generate_table_1_platform_summary(platform_stats):
    """Table 1: Platform comparison summary."""
    rows = []
    for platform in ["openai", "groq", "mistral"]:
        stats = platform_stats[platform]
        rows.append({
            "Platform": PLATFORM_NAMES[platform],
            "Avg WER (norm)": f"{stats['wer_normalized']:.2f}%",
            "Avg WER (raw)": f"{stats['wer_raw']:.2f}%",
            "Speed (x real-time)": f"{stats['speed']:.1f}x",
            "Cost per min": f"${stats['cost_per_min']:.5f}",
            "Cost per hour": f"${stats['cost_per_hour']:.2f}"
        })

    df = pd.DataFrame(rows)

    # Save as markdown
    with open(OUTPUT_DIR / "table_1_platform_summary.md", 'w') as f:
        f.write("# Table 1: Platform Comparison Summary\n\n")
        f.write(df.to_markdown(index=False))
        f.write("\n")

    print("✓ Generated: table_1_platform_summary.md")
    return df


def generate_table_2_optimization_impact(optimization_data):
    """Table 2: Optimization impact."""
    rows = []
    for item in optimization_data:
        rows.append({
            "Platform": PLATFORM_NAMES[item["platform"]],
            "Modification": item["modification"],
            "WER (norm)": f"{item['wer_normalized']:.2f}%",
            "Cost per min": f"${item['cost_per_min']:.5f}",
            "% Cost Savings": f"{item['cost_savings_pct']:.1f}%",
            "Worth It?": item["worth_it"]
        })

    df = pd.DataFrame(rows)

    # Save as markdown
    with open(OUTPUT_DIR / "table_2_optimization_impact.md", 'w') as f:
        f.write("# Table 2: Optimization Impact\n\n")
        f.write(df.to_markdown(index=False))
        f.write("\n")

    print("✓ Generated: table_2_optimization_impact.md")
    return df


def generate_table_3_language_performance(language_stats):
    """Table 3: Per-language performance."""
    rows = []
    for lang in LANGUAGES:
        row_data = {"Language": lang.capitalize()}

        for platform in ["openai", "groq", "mistral"]:
            wer = language_stats[lang].get(platform, float('nan'))
            row_data[PLATFORM_NAMES[platform]] = f"{wer:.2f}%"

        # Find best platform
        wers = {p: language_stats[lang].get(p, float('inf')) for p in ["openai", "groq", "mistral"]}
        best_platform = min(wers, key=wers.get)
        best_wer = wers[best_platform]
        second_best_wer = sorted(wers.values())[1]

        row_data["Best Platform"] = PLATFORM_NAMES[best_platform]
        row_data["WER Difference"] = f"-{second_best_wer - best_wer:.2f}%"

        rows.append(row_data)

    df = pd.DataFrame(rows)

    # Save as markdown
    with open(OUTPUT_DIR / "table_3_language_performance.md", 'w') as f:
        f.write("# Table 3: Per-Language Performance\n\n")
        f.write(df.to_markdown(index=False))
        f.write("\n")

    print("✓ Generated: table_3_language_performance.md")
    return df


# ============================================================================
# MAIN
# ============================================================================

def generate_machine_readable_data(platform_stats, language_stats, optimization_data, cost_data):
    """Generate machine-readable JSON file with all graph and table data."""

    # Prepare graph 1 data - three-panel bar chart
    graph_1_data = {
        "panel_1_accuracy": [],
        "panel_2_cost": [],
        "panel_3_speed": []
    }
    colors = {'openai': '#2ecc71', 'groq': '#e74c3c', 'mistral': '#3498db'}

    for platform in ["openai", "groq", "mistral"]:
        stats = platform_stats[platform]
        graph_1_data["panel_1_accuracy"].append({
            "platform": PLATFORM_NAMES[platform].split()[0],
            "accuracy_percent": 100 - stats["wer_normalized"],
            "wer_normalized": stats["wer_normalized"],
            "color": colors[platform]
        })
        graph_1_data["panel_2_cost"].append({
            "platform": PLATFORM_NAMES[platform].split()[0],
            "cost_per_hour": stats["cost_per_hour"],
            "color": colors[platform]
        })
        graph_1_data["panel_3_speed"].append({
            "platform": PLATFORM_NAMES[platform].split()[0],
            "speed_realtime_factor": stats["speed"],
            "color": colors[platform]
        })

    # Prepare optimization data by platform
    graph_2_data = [d for d in optimization_data if d["platform"] == "openai"]
    graph_3_data = [d for d in optimization_data if d["platform"] == "groq"]
    graph_4_data = [d for d in optimization_data if d["platform"] == "mistral"]

    # Prepare language heatmap data
    graph_5_matrix = []
    graph_5_labeled = {}
    for lang in LANGUAGES:
        row = []
        lang_data = {}
        for platform in ["openai", "groq", "mistral"]:
            wer = language_stats[lang].get(platform, None)
            row.append(wer)
            lang_data[PLATFORM_NAMES[platform]] = wer
        graph_5_matrix.append(row)
        graph_5_labeled[lang.capitalize()] = lang_data

    # Prepare cost by duration data
    graph_6_lines = {}
    colors = {'openai': '#2ecc71', 'groq': '#e74c3c', 'mistral': '#3498db'}
    for platform in ["openai", "groq", "mistral"]:
        sample_points = []
        for duration_min in [1, 5, 10, 30, 60]:
            cost_cents = PRICING[platform] * duration_min * 100
            sample_points.append({
                "duration_min": duration_min,
                "cost_cents": cost_cents
            })
        graph_6_lines[PLATFORM_NAMES[platform]] = {
            "color": colors[platform],
            "cost_per_minute": PRICING[platform],
            "sample_points": sample_points
        }

    # Prepare table data
    table_1_rows = []
    for platform in ["openai", "groq", "mistral"]:
        stats = platform_stats[platform]
        table_1_rows.append({
            "platform": PLATFORM_NAMES[platform],
            "wer_normalized": stats["wer_normalized"],
            "wer_raw": stats["wer_raw"],
            "speed": stats["speed"],
            "cost_per_min": stats["cost_per_min"],
            "cost_per_hour": stats["cost_per_hour"]
        })

    table_2_rows = []
    for item in optimization_data:
        table_2_rows.append({
            "platform": PLATFORM_NAMES[item["platform"]],
            "modification": item["modification"],
            "wer_normalized": item["wer_normalized"],
            "cost_per_min": item["cost_per_min"],
            "cost_savings_pct": item["cost_savings_pct"],
            "worth_it": item["worth_it"]
        })

    table_3_rows = []
    for lang in LANGUAGES:
        wers = {p: language_stats[lang].get(p, float('inf')) for p in ["openai", "groq", "mistral"]}
        best_platform = min(wers, key=wers.get)
        best_wer = wers[best_platform]
        second_best_wer = sorted(wers.values())[1]

        table_3_rows.append({
            "language": lang.capitalize(),
            "openai_wer": language_stats[lang].get("openai"),
            "groq_wer": language_stats[lang].get("groq"),
            "mistral_wer": language_stats[lang].get("mistral"),
            "best_platform": PLATFORM_NAMES[best_platform],
            "wer_difference": -(second_best_wer - best_wer)
        })

    # Find overall winner and best by language
    best_by_language = {}
    for lang in LANGUAGES:
        wers = {p: language_stats[lang].get(p, float('inf')) for p in ["openai", "groq", "mistral"]}
        best_platform = min(wers, key=wers.get)
        best_by_language[lang.capitalize()] = PLATFORM_NAMES[best_platform]

    # Most accurate overall
    sorted_platforms = sorted(platform_stats.items(), key=lambda x: x[1]["wer_normalized"])
    most_accurate = sorted_platforms[0]

    # Build complete data structure
    data = {
        "metadata": {
            "generated": "2026-02-10",
            "description": "Machine-readable data underlying all graphs and tables",
            "languages": LANGUAGES,
            "audio_files": 14,
            "platforms": ["openai", "groq", "mistral"]
        },
        "graph_1_platform_comparison": {
            "title": "Platform Comparison: Accuracy, Cost, and Speed",
            "chart_type": "three_panel_bar_chart",
            "description": "Three separate bar charts showing accuracy, cost per hour, and processing speed for each platform",
            "panel_1": {
                "title": "Accuracy",
                "y_axis": "Accuracy (%)",
                "data": graph_1_data["panel_1_accuracy"]
            },
            "panel_2": {
                "title": "Cost per Hour",
                "y_axis": "Cost per Hour (USD)",
                "data": graph_1_data["panel_2_cost"]
            },
            "panel_3": {
                "title": "Processing Speed",
                "y_axis": "Speed (× real-time)",
                "data": graph_1_data["panel_3_speed"]
            }
        },
        "graph_2_optimization_openai": {
            "title": "OpenAI Whisper - Optimization Impact",
            "platform": "OpenAI Whisper",
            "x_axis": "Audio Modification",
            "y_axis_left": "WER (%)",
            "y_axis_right": "Relative Cost (% of original)",
            "data": [
                {
                    "modification": d["modification"],
                    "wer_normalized": d["wer_normalized"],
                    "relative_cost_percent": 100 - d["cost_savings_pct"]
                }
                for d in graph_2_data
            ]
        },
        "graph_3_optimization_groq": {
            "title": "Groq Whisper Large v3 Turbo - Optimization Impact",
            "platform": "Groq Whisper Large v3 Turbo",
            "x_axis": "Audio Modification",
            "y_axis_left": "WER (%)",
            "y_axis_right": "Relative Cost (% of original)",
            "data": [
                {
                    "modification": d["modification"],
                    "wer_normalized": d["wer_normalized"],
                    "relative_cost_percent": 100 - d["cost_savings_pct"]
                }
                for d in graph_3_data
            ]
        },
        "graph_4_optimization_mistral": {
            "title": "Mistral Voxtral Mini - Optimization Impact",
            "platform": "Mistral Voxtral Mini",
            "x_axis": "Audio Modification",
            "y_axis_left": "WER (%)",
            "y_axis_right": "Relative Cost (% of original)",
            "data": [
                {
                    "modification": d["modification"],
                    "wer_normalized": d["wer_normalized"],
                    "relative_cost_percent": 100 - d["cost_savings_pct"]
                }
                for d in graph_4_data
            ]
        },
        "graph_5_language_heatmap": {
            "title": "Language Performance by Platform (WER %)",
            "rows": [l.capitalize() for l in LANGUAGES],
            "columns": [PLATFORM_NAMES[p] for p in ["openai", "groq", "mistral"]],
            "data_matrix": graph_5_matrix,
            "data_labeled": graph_5_labeled
        },
        "graph_6_cost_by_duration": {
            "title": "Transcription Cost by Audio Duration",
            "x_axis": "Audio Duration (minutes)",
            "y_axis": "Cost (cents)",
            "lines": graph_6_lines
        },
        "table_1_platform_summary": {
            "title": "Platform Comparison Summary",
            "columns": ["Platform", "Avg WER (norm)", "Avg WER (raw)", "Speed (x real-time)", "Cost per min", "Cost per hour"],
            "rows": table_1_rows
        },
        "table_2_optimization_impact": {
            "title": "Optimization Impact",
            "columns": ["Platform", "Modification", "WER (norm)", "Cost per min", "% Cost Savings", "Worth It?"],
            "rows": table_2_rows
        },
        "table_3_language_performance": {
            "title": "Per-Language Performance",
            "columns": ["Language", "OpenAI Whisper", "Groq Whisper Large v3 Turbo", "Mistral Voxtral Mini", "Best Platform", "WER Difference"],
            "rows": table_3_rows
        },
        "key_findings": {
            "winner_overall": "Groq Whisper Large v3 Turbo",
            "winner_rationale": "9x cheaper than OpenAI, 3.8x faster, comparable accuracy",
            "most_accurate": PLATFORM_NAMES[most_accurate[0]],
            "most_accurate_wer": most_accurate[1]["wer_normalized"],
            "optimization_verdict": "Don't use any optimizations - accuracy loss exceeds cost savings",
            "best_by_language": best_by_language
        }
    }

    # Save to JSON
    with open(OUTPUT_DIR / "GRAPH_DATA.json", 'w') as f:
        json.dump(data, f, indent=2)

    print("✓ Generated: GRAPH_DATA.json")


def main():
    print("Loading results (excluding Japanese)...")
    results = load_all_results()

    print("\nCalculating statistics...")
    platform_stats = calculate_platform_averages(results)
    language_stats = calculate_language_performance(results)
    optimization_data = calculate_optimization_impact(results)
    cost_data = calculate_cost_by_duration(results)

    print("\nGenerating graphs...")
    generate_graph_1_platform_comparison(platform_stats)
    generate_graph_2_4_optimization_impact(optimization_data)
    generate_graph_5_language_heatmap(language_stats)
    generate_graph_6_cost_by_duration(cost_data)

    print("\nGenerating tables...")
    generate_table_1_platform_summary(platform_stats)
    generate_table_2_optimization_impact(optimization_data)
    generate_table_3_language_performance(language_stats)

    print("\nGenerating machine-readable data...")
    generate_machine_readable_data(platform_stats, language_stats, optimization_data, cost_data)

    print(f"\n✓ All outputs saved to: {OUTPUT_DIR}/")
    print("\nGenerated files:")
    print("  Graphs: 6 PNG files")
    print("  Tables: 3 Markdown files")
    print("  Data: GRAPH_DATA.json (machine-readable)")
    print("  Note: Japanese data excluded from all analysis")


if __name__ == "__main__":
    main()
