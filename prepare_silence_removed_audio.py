#!/usr/bin/env python3
"""
Remove silence from all audio files using ffmpeg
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

def remove_silence(input_path, output_path, silence_thresh=-50, min_silence_dur=1.0):
    """
    Remove silence from audio file using ffmpeg silenceremove filter

    This removes silence from start, middle, and end of audio.
    Uses conservative settings to avoid cutting off speech.

    Args:
        silence_thresh: Silence threshold in dB (default -50, more conservative than -40)
        min_silence_dur: Minimum silence duration in seconds (default 1.0 second pauses)
    """
    # Note: ffmpeg silenceremove can only remove silence from start and end.
    # To remove silence from the middle, we need to use a different approach.
    # The best approach is to use start_periods=1 (remove initial silence) and
    # window parameter to continuously detect and remove silence throughout.

    cmd = [
        'ffmpeg',
        '-i', str(input_path),
        '-af', (
            f'silenceremove='
            f'start_periods=1:'  # Remove silence from start
            f'start_duration={min_silence_dur}:'
            f'start_threshold={silence_thresh}dB:'
            f'stop_periods=-1:'  # Remove all silence from middle and end
            f'stop_duration={min_silence_dur}:'
            f'stop_threshold={silence_thresh}dB:'
            f'window=0.1:'  # Detection window size
            f'detection=peak'  # Use peak detection
        ),
        '-y',  # Overwrite output file
        str(output_path)
    ]

    try:
        original_duration = get_audio_duration(input_path)
        subprocess.run(cmd, check=True, capture_output=True)
        new_duration = get_audio_duration(output_path)
        reduction = ((original_duration - new_duration) / original_duration) * 100 if original_duration > 0 else 0

        print(f"✓ Removed silence: {output_path.name} ({original_duration:.1f}s → {new_duration:.1f}s, {reduction:.1f}% reduction)")
    except Exception as e:
        print(f"✗ Error: {e}")

def main():
    input_dir = Path("audio/original")
    output_dir = Path("audio/silence-removed")

    output_dir.mkdir(parents=True, exist_ok=True)

    wav_files = sorted(input_dir.glob("*.wav"))

    print(f"Processing {len(wav_files)} audio files...")

    for wav_file in wav_files:
        output_path = output_dir / wav_file.name
        remove_silence(wav_file, output_path)

    print(f"\n✓ All files processed: {len(wav_files)} files with silence removed")

if __name__ == "__main__":
    main()
