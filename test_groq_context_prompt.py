#!/usr/bin/env python3
"""
Test Groq Whisper Large v3 Turbo with original audio files + context prompts
Measures whether providing a prompt improves transcription accuracy.
Note: Previous feature test found Groq skips first 36% of audio when prompt is provided.
"""

import os
import json
import time
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
from test_utils import (
    load_ground_truth,
    calculate_wer,
    calculate_wer_raw,
    get_audio_duration,
    calculate_cost,
    save_results,
    print_summary
)

# Load environment variables from .env file
load_dotenv()

# Groq pricing: $0.00067 per minute
PRICE_PER_MINUTE = 0.00067

# Rate limiting: Add delay between requests
REQUEST_DELAY = 2  # seconds between API calls

def load_context_prompts():
    """Load context prompts for each audio file"""
    with open("context_prompts.json", "r") as f:
        return json.load(f)

def transcribe_file(client, file_path, prompt):
    """Transcribe a single audio file with a context prompt"""
    with open(file_path, "rb") as audio_file:
        start_time = time.time()
        transcript = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=audio_file,
            prompt=prompt
        )
        end_time = time.time()

    return transcript.text, end_time - start_time

def main():
    client = Groq()

    audio_dir = Path("audio/original")
    ground_truth = load_ground_truth()
    context_prompts = load_context_prompts()

    results = {
        "platform": "Groq",
        "model": "whisper-large-v3-turbo",
        "test_type": "context_prompt",
        "audio_modification": "none (context prompt added)",
        "price_per_minute_usd": PRICE_PER_MINUTE,
        "transcriptions": [],
        "summary": {}
    }

    wav_files = sorted(audio_dir.glob("*.wav"))
    total_transcription_time = 0

    print(f"Testing Groq Whisper with {len(wav_files)} original audio files + context prompts...")
    print(f"Rate limit delay: {REQUEST_DELAY}s between requests\n")

    for i, wav_file in enumerate(wav_files, 1):
        print(f"[{i}/{len(wav_files)}] Processing {wav_file.name}...", end=" ")

        # Get ground truth
        file_key = wav_file.stem
        if file_key not in ground_truth:
            print(f"⚠ No ground truth for {wav_file.name}, skipping")
            continue

        # Get context prompt for this file
        if file_key not in context_prompts:
            print(f"⚠ No context prompt for {wav_file.name}, skipping")
            continue

        prompt = context_prompts[file_key]["prompt"]
        reference_normalized = ground_truth[file_key]["normalized"]
        reference_raw = ground_truth[file_key]["raw"]

        # Get audio duration
        duration = get_audio_duration(wav_file)

        # Transcribe with context prompt
        try:
            transcribed_text, transcription_time = transcribe_file(client, wav_file, prompt)
            total_transcription_time += transcription_time

            # Calculate metrics
            wer_normalized = calculate_wer(reference_normalized, transcribed_text)
            wer_raw = calculate_wer_raw(reference_raw, transcribed_text)
            cost = calculate_cost(duration, PRICE_PER_MINUTE)

            results["transcriptions"].append({
                "file": wav_file.name,
                "duration_seconds": round(duration, 2),
                "transcription_time_seconds": round(transcription_time, 3),
                "context_prompt": prompt,
                "reference_normalized": reference_normalized,
                "reference_raw": reference_raw,
                "transcribed_text": transcribed_text,
                "wer_normalized": wer_normalized,
                "wer_raw": wer_raw,
                "cost_usd": cost
            })

            print(f"✓ WER (norm): {wer_normalized:.2f}%, WER (raw): {wer_raw:.2f}%, Time: {transcription_time:.2f}s, Cost: ${cost:.6f}")

        except Exception as e:
            print(f"✗ Error: {e}")
            results["transcriptions"].append({
                "file": wav_file.name,
                "error": str(e)
            })

        # Rate limiting: Sleep between requests (don't sleep after last request)
        if i < len(wav_files):
            time.sleep(REQUEST_DELAY)

    # Add summary
    results["summary"] = {
        "total_files": len([t for t in results["transcriptions"] if "error" not in t]),
        "failed_files": len([t for t in results["transcriptions"] if "error" in t]),
        "total_transcription_time_seconds": round(total_transcription_time, 2)
    }

    # Save results
    save_results(results, "groq_context_prompt.json")
    print_summary(results)

if __name__ == "__main__":
    main()
