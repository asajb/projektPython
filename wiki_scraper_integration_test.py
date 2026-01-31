#!/usr/bin/env python3
"""
Integration test for wiki_scraper module.

This test loads HTML from a local file instead of fetching from the web,
and verifies that the main functionality (summary extraction) works correctly.

Usage:
    python wiki_scraper_integration_test.py

Exit codes:
    0 - All tests passed
    1 - Test failed (assertion error or exception)
"""

import sys
import os
from wiki_scraper import Scraper
import requests

def download_html():
    headers = {'User-agent': 'Python homework (piotr1wojtas@gmail.com)'}
    url = 'https://bulbapedia.bulbagarden.net/wiki/Team_Rocket'
 
    response = requests.get(url, headers=headers)
    html = response.text

    with open('team_rocket.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print('Saved Team Rocket HTML to team_rocket.html')
    print(f'File size: {len(html)} bytes')

def test_team_rocket_summary():
    print("Running integration test: Team Rocket summary extraction")
    print("-" * 60)
    
    # Path to the local HTML file
    download_html()
    html_file = "team_rocket.html"
    
    # Check if file exists
    if not os.path.exists(html_file):
        print(f"ERROR: HTML file '{html_file}' not found!")
        print("Please ensure the file exists in the current directory.")
        return False
    
    print(f"Loading HTML from: {html_file}")
    
    try:
        # Create scraper instance with local file
        scraper = Scraper("", "Team Rocket", html_file)
        
        # Extract summary
        summary = scraper.give_summary()
        
        if not summary:
            print("ERROR: No summary extracted!")
            return False
        
        print(f"\nExtracted summary ({len(summary)} characters):")
        print(f"{summary[:100]}...")
        print()
        
        # Test 1: Check if summary starts with "Team Rocket"
        if not summary.startswith("Team Rocket"):
            print(f"FAIL: Summary should start with 'Team Rocket'")
            print(f"Actually starts with: '{summary[:20]}'")
            return False
        print("OK: Summary starts with 'Team Rocket'")
        
        # Test 2: Check if summary ends with "outpost in the Sevii Islands."
        expected_ending = "outpost in the Sevii Islands."
        if not summary.endswith(expected_ending):
            print(f"FAIL: Summary should end with '{expected_ending}'")
            print(f"Actually ends with: '...{summary[-50:]}'")
            return False
        print(f"OK: Summary ends with '{expected_ending}'")
        
        # Test 3: Check if summary contains key information
        key_phrases = [
            "Japanese:",
            "Rocket",
            "villainous team",
            "Pokémon",
            "Kanto",
            "Johto"
        ]
        
        for phrase in key_phrases:
            if phrase not in summary:
                print(f"FAIL: Summary should contain '{phrase}'")
                return False
        print(f"OK: Summary contains all key phrases")
        
        print()
        print("=" * 60)
        print("ALL TESTS PASSED")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"ERROR: Exception occurred during test:")
        print(f"{type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print()
    print("=" * 60)
    print("WIKI SCRAPER INTEGRATION TEST")
    print("=" * 60)
    print()
    
    success = test_team_rocket_summary()
    
    if success:
        sys.exit(0)
    else:
        print()
        print("TEST FAILED!")
        sys.exit(1)


if __name__ == "__main__":
    main()
