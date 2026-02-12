#!/usr/bin/env python3
"""
Create 2x speed versions of all audio files using ffmpeg
"""

import subprocess
from pathlib import Path

def speed_up_audio(input_path, output_path, speed_factor=2.0):
    """Speed up audio using ffmpeg"""
    cmd = [
        'ffmpeg',
        '-i', str(input_path),
        '-filter:a', f'atempo={speed_factor}',
        '-y',  # Overwrite output file
        str(output_path)
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    print(f"✓ Created 2x speed: {output_path.name}")

def main():
    input_dir = Path("audio/original")
    output_dir = Path("audio/2x-speed")

    output_dir.mkdir(parents=True, exist_ok=True)

    wav_files = sorted(input_dir.glob("*.wav"))

    print(f"Processing {len(wav_files)} audio files...")

    for wav_file in wav_files:
        output_path = output_dir / wav_file.name
        try:
            speed_up_audio(wav_file, output_path, speed_factor=2.0)
        except subprocess.CalledProcessError as e:
            print(f"✗ Error processing {wav_file.name}: {e}")

    print(f"\n✓ All files processed: {len(wav_files)} files at 2x speed")

if __name__ == "__main__":
    main()
