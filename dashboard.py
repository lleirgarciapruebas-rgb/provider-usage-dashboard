#!/usr/bin/env python3
"""Quick CLI dashboard for OpenAI + Anthropic usage."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, List

OPENAI_ENDPOINT = "https://api.openai.com/v1/usage"
ANTHROPIC_ENDPOINT = "https://api.anthropic.com/v1/usage"


def http_get(url: str, headers: Dict[str, str]) -> Dict:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def daterange(days: int) -> List[str]:
    today = dt.date.today()
    return [str(today - dt.timedelta(days=offset)) for offset in range(days)][::-1]


def summarize_numeric(items: List[Dict]) -> Dict[str, float]:
    totals: Dict[str, float] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        for key, value in item.items():
            if isinstance(value, (int, float)):
                totals[key] = totals.get(key, 0) + value
    return totals


def format_totals(totals: Dict[str, float]) -> str:
    if not totals:
        return "(no numeric counters reported)"
    ordered = sorted(totals.items())
    parts = [f"{k}: {v}" for k, v in ordered]
    return ", ".join(parts)


def openai_usage(days: int) -> List[str]:
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return ["OPENAI_API_KEY not set"]
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    lines = ["OpenAI usage"]
    for day in daterange(days):
        url = f"{OPENAI_ENDPOINT}?date={urllib.parse.quote(day)}"
        try:
            payload = http_get(url, headers)
        except urllib.error.HTTPError as exc:
            lines.append(f"  {day}: error {exc.code} {exc.reason}")
            continue
        totals = summarize_numeric(payload.get('data', []))
        if not totals:
            lines.append(f"  {day}: no usage recorded")
        else:
            lines.append(f"  {day}: {format_totals(totals)}")
    return lines


def anthropic_usage(start: str, end: str) -> List[str]:
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        return ["Anthropic usage", "  ANTHROPIC_API_KEY not set (skip)"]
    params = urllib.parse.urlencode({
        'start_date': start,
        'end_date': end
    })
    url = f"{ANTHROPIC_ENDPOINT}?{params}"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01"
    }
    lines = ["Anthropic usage"]
    try:
        payload = http_get(url, headers)
    except urllib.error.HTTPError as exc:
        lines.append(f"  error {exc.code} {exc.reason}")
        return lines

    if isinstance(payload, dict):
        totals = summarize_numeric(payload.get('data', []))
        if totals:
            lines.append(f"  {format_totals(totals)}")
        else:
            lines.append(f"  raw: {json.dumps(payload)[:200]}…")
    else:
        lines.append("  Unexpected response")
    return lines


def main():
    parser = argparse.ArgumentParser(description='Show OpenAI + Anthropic usage for recent days')
    parser.add_argument('--days', type=int, default=7, help='How many past days to fetch (default: 7)')
    args = parser.parse_args()

    days = max(1, args.days)
    start = str(dt.date.today() - dt.timedelta(days=days - 1))
    end = str(dt.date.today())

    sections = [openai_usage(days), anthropic_usage(start, end)]
    for block in sections:
        print("\n".join(block))
        print()


if __name__ == '__main__':
    main()
