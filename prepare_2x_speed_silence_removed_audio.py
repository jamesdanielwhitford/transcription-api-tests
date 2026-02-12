#!/usr/bin/env python3
"""
Create 2x speed + silence removed versions of all audio files using ffmpeg
"""

import subprocess
from pathlib import Path
import json

def get_audio_duration(file_path):
    """Get audio duration in seconds using ffprobe"""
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

def process_audio(input_path, output_path, speed_factor=2.0, silence_thresh=-50, min_silence_dur=1.0):
    """
    Remove silence from throughout audio then speed up using ffmpeg

    Uses conservative silence detection to avoid cutting speech.
    """
    # Build silenceremove filter that removes silence from start, middle, and end
    silence_filter = (
        f'silenceremove='
        f'start_periods=1:'
        f'start_duration={min_silence_dur}:'
        f'start_threshold={silence_thresh}dB:'
        f'stop_periods=-1:'
        f'stop_duration={min_silence_dur}:'
        f'stop_threshold={silence_thresh}dB:'
        f'window=0.1:'
        f'detection=peak'
    )

    cmd = [
        'ffmpeg',
        '-i', str(input_path),
        '-af', f'{silence_filter},atempo={speed_factor}',
        '-y',  # Overwrite output file
        str(output_path)
    ]

    try:
        original_duration = get_audio_duration(input_path)
        subprocess.run(cmd, check=True, capture_output=True)
        new_duration = get_audio_duration(output_path)
        reduction = ((original_duration - new_duration) / original_duration) * 100 if original_duration > 0 else 0

        print(f"✓ Created 2x speed + silence removed: {output_path.name} ({original_duration:.1f}s → {new_duration:.1f}s, {reduction:.1f}% reduction)")
    except Exception as e:
        print(f"✗ Error: {e}")

def main():
    input_dir = Path("audio/original")
    output_dir = Path("audio/2x-speed-silence-removed")

    output_dir.mkdir(parents=True, exist_ok=True)

    wav_files = sorted(input_dir.glob("*.wav"))

    print(f"Processing {len(wav_files)} audio files...")

    for wav_file in wav_files:
        output_path = output_dir / wav_file.name
        process_audio(wav_file, output_path, speed_factor=2.0)

    print(f"\n✓ All files processed: {len(wav_files)} files at 2x speed with silence removed")

if __name__ == "__main__":
    main()
