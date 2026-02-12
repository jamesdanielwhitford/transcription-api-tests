# Transcription API Tests

Test code and results comparing three speech-to-text APIs: **OpenAI Whisper**, **Groq Whisper Large v3 Turbo**, and **Mistral Voxtral Mini**.

Tests cover accuracy (WER), speed, cost, and cost optimization techniques across 14 audio files in 4 languages (English, Spanish, French, German). Audio samples are from the [Google FLEUR dataset](https://huggingface.co/datasets/google/fleurs).

This repo accompanies the article: [Transcription AI Models: An Agent Experience Guide](#) <!-- TODO: add link -->

## Results

| Platform | Accuracy (WER) | Speed | Cost/hour |
|----------|----------------|-------|-----------|
| Mistral Voxtral Mini | **14.63%** | 11.4x | $0.18 |
| OpenAI Whisper | 16.35% | 4.3x | $0.36 |
| Groq Whisper Large v3 Turbo | 16.91% | **16.4x** | **$0.04** |

**Best value:** Groq (9x cheaper than OpenAI, 3.8x faster, comparable accuracy)
**Best accuracy:** Mistral (14.63% WER)

### Cost optimization techniques tested

| Technique | Cost Savings | Accuracy Impact | Verdict |
|-----------|-------------|-----------------|---------|
| 2x speed audio | 50% | +7-8% WER | Not worth it |
| Silence removal | 17% | +55-78% WER | Not worth it |
| Combined | 58% | +67-122% WER | Not worth it |

All optimization techniques hurt accuracy more than they save on cost. Use original audio.

### Context prompting

Providing context prompts only helps with proper nouns, not general speech. On Groq, context prompts cause a critical bug where the first ~36% of audio is skipped.

## Structure

```
.
├── audio/
│   ├── original/              # 14 source audio files (WAV)
│   ├── 2x-speed/              # Same files at 2x speed
│   ├── silence-removed/       # Same files with silence removed
│   ├── 2x-speed-silence-removed/  # Both modifications combined
│   └── transcriptions.json    # Ground truth transcriptions
├── results/                   # Raw test results (15 JSON files)
├── analysis_output/           # Generated graphs, tables, and data
├── test_*.py                  # Test scripts (15 total)
├── prepare_*.py               # Audio preparation scripts
├── analyze_results.py         # Generate graphs and tables
├── analyze_context_prompts.py # Context prompt analysis
├── generate_context_prompt_graph.py  # Context prompt graphs
├── run_all_tests.py           # Run all tests at once
├── print_summary_stats.py     # Print summary to console
├── test_utils.py              # Shared utilities (WER calculation, etc.)
├── context_prompts.json       # Context prompts per audio file
└── requirements.txt
```

## Running the tests

### Prerequisites

- Python 3.10+
- ffmpeg (for audio preparation)
- API keys for OpenAI, Groq, and Mistral

### Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
```

### Prepare modified audio

The `audio/original/` files are included. To regenerate the modified versions:

```bash
python prepare_2x_speed_audio.py
python prepare_silence_removed_audio.py
python prepare_2x_speed_silence_removed_audio.py
```

### Run tests

```bash
# Run all 15 tests
python run_all_tests.py

# Run tests for one platform
python run_all_tests.py --platform openai
python run_all_tests.py --platform groq
python run_all_tests.py --platform mistral

# Run one test type across all platforms
python run_all_tests.py --test original

# Run context prompt tests individually
python test_openai_context_prompt.py
python test_groq_context_prompt.py
python test_mistral_context_prompt.py
```

### Generate analysis

```bash
python analyze_results.py              # Graphs 1-6 and tables
python generate_context_prompt_graph.py # Graphs 7-8
python analyze_context_prompts.py       # Context prompt comparison (console)
python print_summary_stats.py           # Quick summary (console)
```

## Audio files

14 files from the Google FLEUR dataset across 4 languages:

| Language | Files | Durations |
|----------|-------|-----------|
| English | 5 | 5s, 10s, 15s, 20s, 25.7s |
| Spanish | 3 | 10s, 15s, 25s |
| French | 3 | 10s, 15s, 23.7s |
| German | 3 | 10s, 15s, 25.1s |

## WER methodology

Each transcription is scored two ways:

- **WER (normalized):** Lowercase, no punctuation. Standard word-level accuracy metric.
- **WER (raw):** Preserves punctuation and capitalization. Character-level Levenshtein distance. Tests formatting ability.

Ground truth transcriptions come directly from the FLEUR dataset.

## Pre-computed results

The `results/` directory contains all test outputs so you can explore the data without running the tests yourself. Each JSON file includes per-file transcriptions, WER scores, timing, and cost.

The `analysis_output/` directory contains 8 graphs (PNG, 300 DPI), 3 markdown tables, and a machine-readable `GRAPH_DATA.json`.
