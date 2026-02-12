# Analysis Output

Graphs, tables, and summary data generated from the transcription API test results.

Covers 4 languages (English, Spanish, French, German) across 14 audio files.

## Files

### Graphs (PNG, 300 DPI)
1. **graph_1_platform_comparison.png** - Three-panel bar chart (accuracy, cost, speed)
2. **graph_2_optimization_openai.png** - OpenAI optimization impact (WER vs cost)
3. **graph_3_optimization_groq.png** - Groq optimization impact
4. **graph_4_optimization_mistral.png** - Mistral optimization impact
5. **graph_5_language_heatmap.png** - 4 languages x 3 platforms heatmap
6. **graph_6_cost_by_duration.png** - Cost scaling by audio duration
7. **graph_7_context_prompt_impact.png** - Context prompt impact (aggregate)
8. **graph_8_context_prompt_per_file.png** - Context prompt impact (per file)

### Tables (Markdown)
1. **table_1_platform_summary.md** - Platform comparison summary
2. **table_2_optimization_impact.md** - Optimization results with verdicts
3. **table_3_language_performance.md** - Per-language WER breakdown

### Data
- **GRAPH_DATA.json** - Machine-readable data for all graphs and tables

## Colors
- **OpenAI:** Green (#2ecc71)
- **Groq:** Red (#e74c3c)
- **Mistral:** Blue (#3498db)

## Regenerating

```bash
python analyze_results.py
python generate_context_prompt_graph.py
```
