#!/usr/bin/env python3
"""
Quick summary statistics from test results.
Prints key metrics to console for easy reference.
"""

import json
import statistics
from pathlib import Path

RESULTS_DIR = Path("results")
PRICING = {"openai": 0.006, "groq": 0.00067, "mistral": 0.003}
PLATFORM_NAMES = {
    "openai": "OpenAI Whisper",
    "groq": "Groq Whisper Large v3 Turbo",
    "mistral": "Mistral Voxtral Mini"
}

def print_stats():
    print("=" * 80)
    print("TRANSCRIPTION API TEST RESULTS - QUICK SUMMARY")
    print("=" * 80)
    print()

    # Original audio stats
    print("📊 ORIGINAL AUDIO PERFORMANCE")
    print("-" * 80)
    print(f"{'Platform':<30} {'WER (norm)':<12} {'WER (raw)':<12} {'Speed':<10} {'Cost/hr'}")
    print("-" * 80)

    for platform in ["openai", "groq", "mistral"]:
        with open(RESULTS_DIR / f"{platform}_original.json", 'r') as f:
            data = json.load(f)

        trans = data["transcriptions"]
        wer_norm = statistics.mean([t["wer_normalized"] for t in trans])
        wer_raw = statistics.mean([t["wer_raw"] for t in trans])
        speeds = [t["duration_seconds"] / t["transcription_time_seconds"] for t in trans]
        speed = statistics.mean(speeds)
        cost_per_hour = PRICING[platform] * 60

        print(f"{PLATFORM_NAMES[platform]:<30} {wer_norm:>6.2f}%     {wer_raw:>6.2f}%     {speed:>6.1f}x    ${cost_per_hour:.2f}")

    print()
    print("🏆 WINNER: Groq - 9x cheaper, 3.7x faster than OpenAI with better accuracy")
    print()

    # Optimization impact
    print("⚠️  OPTIMIZATION TECHNIQUES - ALL FAILED")
    print("-" * 80)

    mods = [
        ("2x_speed", "2x Speed Audio", 50.0),
        ("silence_removed", "Silence Removed", 17.2),
        ("2x_speed_silence_removed", "Combined", 58.6)
    ]

    for mod_key, mod_name, savings in mods:
        print(f"\n{mod_name} (Cost savings: {savings:.1f}%)")
        print(f"{'Platform':<30} {'Original WER':<15} {'Modified WER':<15} {'Increase'}")
        print("-" * 80)

        for platform in ["openai", "groq", "mistral"]:
            with open(RESULTS_DIR / f"{platform}_original.json", 'r') as f:
                orig = json.load(f)
            with open(RESULTS_DIR / f"{platform}_{mod_key}.json", 'r') as f:
                mod = json.load(f)

            orig_wer = statistics.mean([t["wer_normalized"] for t in orig["transcriptions"]])
            mod_wer = statistics.mean([t["wer_normalized"] for t in mod["transcriptions"]])
            increase = mod_wer - orig_wer

            print(f"{PLATFORM_NAMES[platform]:<30} {orig_wer:>6.2f}%        {mod_wer:>6.2f}%        +{increase:.2f}%")

    print()
    print("❌ VERDICT: Don't use any optimizations - accuracy loss > cost savings")
    print()

    # Language performance
    print("🌍 PER-LANGUAGE PERFORMANCE (Original Audio)")
    print("-" * 80)
    print(f"{'Language':<15} {'OpenAI':<12} {'Groq':<12} {'Mistral':<12} {'Winner'}")
    print("-" * 80)

    languages = {
        "english": "English",
        "spanish": "Spanish",
        "french": "French",
        "german": "German"
    }

    for lang_key, lang_name in languages.items():
        wers = {}
        for platform in ["openai", "groq", "mistral"]:
            with open(RESULTS_DIR / f"{platform}_original.json", 'r') as f:
                data = json.load(f)

            lang_trans = [t for t in data["transcriptions"] if t["file"].startswith(lang_key)]
            if lang_trans:
                wers[platform] = statistics.mean([t["wer_normalized"] for t in lang_trans])

        best = min(wers, key=wers.get)

        print(f"{lang_name:<15} {wers.get('openai', 0):>6.2f}%     {wers.get('groq', 0):>6.2f}%     {wers.get('mistral', 0):>6.2f}%     {PLATFORM_NAMES[best]}")

    print()
    print("=" * 80)
    print("📁 Full analysis: analysis_output/")
    print("=" * 80)
    print()

if __name__ == "__main__":
    print_stats()
