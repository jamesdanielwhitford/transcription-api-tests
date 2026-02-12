"""
Shared utilities for transcription tests
"""

import json
import time
from pathlib import Path
import Levenshtein
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def load_ground_truth():
    """Load ground truth transcriptions from JSON and convert to dict keyed by filename"""
    with open("audio/transcriptions.json", "r") as f:
        data = json.load(f)

    # Convert array format to dict keyed by filename (without .wav extension)
    ground_truth = {}
    for item in data["audio_files"]:
        filename_without_ext = item["filename"].replace(".wav", "")
        ground_truth[filename_without_ext] = {
            "raw": item["raw_transcription"],
            "normalized": item["normalized_transcription"],
            "language": item["language"]
        }

    return ground_truth

def normalize_text(text):
    """Normalize text for comparison (lowercase, remove punctuation, strip whitespace)"""
    import string
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    return text.lower().strip()

def clean_text_for_raw_comparison(text):
    """Clean text for raw comparison (preserve punctuation/caps, just strip whitespace)"""
    return text.strip()

def calculate_wer(reference, hypothesis):
    """
    Calculate Word Error Rate (WER) - normalized version (no punctuation/capitalization)

    Args:
        reference: Ground truth text
        hypothesis: Transcribed text

    Returns:
        float: WER as a percentage
    """
    ref_words = normalize_text(reference).split()
    hyp_words = normalize_text(hypothesis).split()

    distance = Levenshtein.distance(" ".join(ref_words), " ".join(hyp_words))
    wer = (distance / len(ref_words)) * 100 if ref_words else 0

    return round(wer, 2)

def calculate_wer_raw(reference, hypothesis):
    """
    Calculate Word Error Rate (WER) - raw version (with punctuation/capitalization)

    Args:
        reference: Ground truth text (with punctuation)
        hypothesis: Transcribed text (with punctuation)

    Returns:
        float: WER as a percentage
    """
    ref_clean = clean_text_for_raw_comparison(reference)
    hyp_clean = clean_text_for_raw_comparison(hypothesis)

    distance = Levenshtein.distance(ref_clean, hyp_clean)
    wer = (distance / len(ref_clean)) * 100 if ref_clean else 0

    return round(wer, 2)

def get_audio_duration(file_path):
    """Get audio duration in seconds using ffprobe"""
    import subprocess
    import json

    cmd = [
        'ffprobe',
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        str(file_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)
    return float(data['format']['duration'])

def calculate_cost(duration_seconds, price_per_minute):
    """Calculate transcription cost"""
    duration_minutes = duration_seconds / 60.0
    return round(duration_minutes * price_per_minute, 6)

def save_results(results, output_file):
    """Save test results to JSON file"""
    output_path = Path("results") / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n✓ Results saved to: {output_path}")

def print_summary(results):
    """Print test summary"""
    successful_transcriptions = [t for t in results["transcriptions"] if "error" not in t]
    total_files = len(successful_transcriptions)

    if total_files == 0:
        print(f"\n{'='*60}")
        print(f"Test Summary: {results['platform']} - {results['test_type']}")
        print(f"{'='*60}")
        print(f"⚠ No files were successfully processed")
        print(f"{'='*60}")
        return

    total_duration = sum(t["duration_seconds"] for t in successful_transcriptions)
    total_cost = sum(t["cost_usd"] for t in successful_transcriptions)
    avg_wer_normalized = sum(t["wer_normalized"] for t in successful_transcriptions) / total_files
    avg_wer_raw = sum(t["wer_raw"] for t in successful_transcriptions) / total_files
    total_time = results["summary"]["total_transcription_time_seconds"]

    print(f"\n{'='*60}")
    print(f"Test Summary: {results['platform']} - {results['test_type']}")
    print(f"{'='*60}")
    print(f"Files processed: {total_files}")
    print(f"Total audio duration: {total_duration:.1f}s")
    print(f"Total transcription time: {total_time:.2f}s")
    print(f"Speed factor: {total_duration/total_time:.2f}x real-time")
    print(f"Total cost: ${total_cost:.6f}")
    print(f"Average WER (normalized): {avg_wer_normalized:.2f}%")
    print(f"Average WER (raw): {avg_wer_raw:.2f}%")
    print(f"{'='*60}")
