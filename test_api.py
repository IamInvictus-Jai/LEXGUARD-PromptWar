#!/usr/bin/env python3
"""
Simple test script for the LexGuard API.
Usage: python test_api.py <path_to_pdf_or_docx>
"""

import sys
import requests
from pathlib import Path


def test_analyze_endpoint(file_path: str):
    url = "http://localhost:8000/api/v1/analyze"

    file_path_obj = Path(file_path)
    if not file_path_obj.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    print(f"Analyzing: {file_path_obj.name}")
    print(f"File size: {file_path_obj.stat().st_size / 1024:.2f} KB")
    print()

    with open(file_path, "rb") as f:
        files = {"file": (file_path_obj.name, f, "application/pdf")}
        print("Sending request to API...")
        response = requests.post(url, files=files, timeout=300)

    if response.status_code == 200:
        result = response.json()
        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"\nDocument: {result['document_name']}")
        print(f"Contract Type: {result['contract_type']}")
        print(f"Overall Risk Score: {result['overall_risk_score']}/10")
        print(f"Overall Risk Level: {result['overall_risk_level'].upper()}")
        print(f"\nSummary:\n{result['summary']}")
        print(f"\nClauses Analyzed: {result['total_clauses_analyzed']}")
        print(f"Flagged Clauses: {result['flagged_clauses']}")

        if result['top_concerns']:
            print("\n" + "-" * 80)
            print("TOP CONCERNS:")
            print("-" * 80)
            for i, concern in enumerate(result['top_concerns'], 1):
                print(f"\n{i}. {concern['title']}")
                print(f"   Risk Level: {concern['risk_level'].upper()} ({concern['risk_score']}/10)")
                print(f"   {concern['summary']}")

        if result['negotiation_priorities']:
            print("\n" + "-" * 80)
            print("NEGOTIATION PRIORITIES:")
            print("-" * 80)
            for i, priority in enumerate(result['negotiation_priorities'], 1):
                print(f"\n{i}. {priority['title']} [{priority['priority'].upper()}]")
                print(f"   {priority['suggestion']}")

        print("\n" + "-" * 80)
        print("METADATA:")
        print("-" * 80)
        metadata = result['metadata']
        print(f"Model: {metadata['model_used']}")
        print(f"Passes: {metadata['passes_executed']}")
        print(f"Chunks: {metadata['chunks_processed']}")
        print(f"Tokens: {metadata['total_tokens_used']}")
        print(f"Time: {metadata['processing_time_ms']}ms")
        print()

    else:
        print(f"\nError: {response.status_code}")
        print(response.json())


def test_health_endpoint():
    url = "http://localhost:8000/api/health"
    print("Testing health endpoint...")
    response = requests.get(url)

    if response.status_code == 200:
        print("✓ Health check passed")
        print(response.json())
        return True
    else:
        print("✗ Health check failed")
        print(response.json())
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <path_to_pdf_or_docx>")
        print("\nFirst, let's check if the API is running...")
        if test_health_endpoint():
            print("\nAPI is running! Now provide a file path to analyze.")
        else:
            print("\nAPI is not running. Start it with: python -m app.main")
        sys.exit(1)

    file_path = sys.argv[1]
    test_analyze_endpoint(file_path)
