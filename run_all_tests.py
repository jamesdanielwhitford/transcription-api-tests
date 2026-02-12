#!/usr/bin/env python3
"""
Master script to run all transcription tests

This script runs all 15 tests (3 platforms × 5 test types):
- OpenAI: original, 2x speed, silence removed, 2x + silence removed, context prompt
- Groq: original, 2x speed, silence removed, 2x + silence removed, context prompt
- Mistral: original, 2x speed, silence removed, 2x + silence removed, context prompt

Usage:
    python run_all_tests.py                    # Run all tests
    python run_all_tests.py --platform openai  # Run only OpenAI tests
    python run_all_tests.py --platform groq    # Run only Groq tests
    python run_all_tests.py --platform mistral # Run only Mistral tests
    python run_all_tests.py --test original    # Run only original audio tests
"""

import subprocess
import sys
import argparse
from pathlib import Path

TESTS = {
    "openai": [
        "test_openai_original.py",
        "test_openai_2x_speed.py",
        "test_openai_silence_removed.py",
        "test_openai_2x_speed_silence_removed.py",
        "test_openai_context_prompt.py"
    ],
    "groq": [
        "test_groq_original.py",
        "test_groq_2x_speed.py",
        "test_groq_silence_removed.py",
        "test_groq_2x_speed_silence_removed.py",
        "test_groq_context_prompt.py"
    ],
    "mistral": [
        "test_mistral_original.py",
        "test_mistral_2x_speed.py",
        "test_mistral_silence_removed.py",
        "test_mistral_2x_speed_silence_removed.py",
        "test_mistral_context_prompt.py"
    ]
}

def run_test(test_file):
    """Run a single test file"""
    print(f"\n{'='*70}")
    print(f"Running: {test_file}")
    print(f"{'='*70}\n")

    try:
        result = subprocess.run(
            ["python3", test_file],
            check=True,
            capture_output=False
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Test failed: {test_file}")
        print(f"Error: {e}")
        return False
    except FileNotFoundError:
        print(f"\n✗ Test file not found: {test_file}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Run transcription tests")
    parser.add_argument(
        "--platform",
        choices=["openai", "groq", "mistral"],
        help="Run tests for specific platform only"
    )
    parser.add_argument(
        "--test",
        choices=["original", "2x_speed", "silence_removed", "2x_speed_silence_removed", "context_prompt"],
        help="Run specific test type only"
    )

    args = parser.parse_args()

    # Determine which tests to run
    tests_to_run = []

    if args.platform:
        # Run all tests for specific platform
        tests_to_run = TESTS[args.platform]
    elif args.test:
        # Run specific test type across all platforms
        test_suffix = f"_{args.test}.py"
        for platform_tests in TESTS.values():
            tests_to_run.extend([t for t in platform_tests if t.endswith(test_suffix)])
    else:
        # Run all tests
        for platform_tests in TESTS.values():
            tests_to_run.extend(platform_tests)

    print(f"\n{'='*70}")
    print(f"Running {len(tests_to_run)} tests")
    print(f"{'='*70}")

    # Run tests
    passed = 0
    failed = 0

    for test_file in tests_to_run:
        if run_test(test_file):
            passed += 1
        else:
            failed += 1

    # Summary
    print(f"\n{'='*70}")
    print(f"Test Summary")
    print(f"{'='*70}")
    print(f"Total tests: {len(tests_to_run)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"{'='*70}\n")

    # Exit with error code if any tests failed
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
