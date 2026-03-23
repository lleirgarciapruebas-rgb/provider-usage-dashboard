# Provider Usage Dashboard

CLI dashboard to see recent usage (requests/tokens) for OpenAI and Anthropic APIs.

## Requirements
- `OPENAI_API_KEY` env var (already set in this workspace).
- `ANTHROPIC_API_KEY` env var for Anthropic (add it to the environment or store it securely before running).

## Run
```
projects/provider-usage-dashboard/dashboard.py --days 5
```
Outputs two sections (OpenAI + Anthropic). For each day it prints any numeric counters returned by the provider.

## Notes
- OpenAI only exposes usage by individual day, so the script iterates per-day and aggregates numeric fields.
- Anthropic section will skip until an API key is provided. Once the key is available, it calls `GET /v1/usage?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` and prints any numeric metrics it finds.
- Extend later to dump JSON into a markdown dashboard or feed a plotting tool.
