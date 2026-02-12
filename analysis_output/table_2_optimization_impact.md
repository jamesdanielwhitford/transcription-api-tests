# Table 2: Optimization Impact

| Platform                    | Modification    | WER (norm)   | Cost per min   | % Cost Savings   | Worth It?   |
|:----------------------------|:----------------|:-------------|:---------------|:-----------------|:------------|
| Groq Whisper Large v3 Turbo | Original        | 16.91%       | $0.00067       | 0.0%             | baseline    |
| Groq Whisper Large v3 Turbo | Context Prompt  | 12.55%       | $0.00067       | 0.0%             | ✓ Yes       |
| Groq Whisper Large v3 Turbo | 2x Speed        | 24.66%       | $0.00067       | 50.0%            | ✗ No        |
| Groq Whisper Large v3 Turbo | Silence Removed | 71.85%       | $0.00067       | 16.8%            | ✗ No        |
| Groq Whisper Large v3 Turbo | Combined        | 110.94%      | $0.00067       | 58.4%            | ✗ No        |
| Mistral Voxtral Mini        | Original        | 14.63%       | $0.00300       | 0.0%             | baseline    |
| Mistral Voxtral Mini        | Context Prompt  | 12.17%       | $0.00300       | 0.0%             | ✓ Yes       |
| Mistral Voxtral Mini        | 2x Speed        | 21.27%       | $0.00300       | 50.0%            | ✗ No        |
| Mistral Voxtral Mini        | Silence Removed | 92.63%       | $0.00300       | 16.8%            | ✗ No        |
| Mistral Voxtral Mini        | Combined        | 135.86%      | $0.00300       | 58.4%            | ✗ No        |
| OpenAI Whisper              | Original        | 16.35%       | $0.00600       | 0.0%             | baseline    |
| OpenAI Whisper              | Context Prompt  | 12.57%       | $0.00600       | 0.0%             | ✓ Yes       |
| OpenAI Whisper              | 2x Speed        | 24.72%       | $0.00600       | 50.0%            | ✗ No        |
| OpenAI Whisper              | Silence Removed | 74.88%       | $0.00600       | 16.8%            | ✗ No        |
| OpenAI Whisper              | Combined        | 83.75%       | $0.00600       | 58.4%            | ✗ No        |
