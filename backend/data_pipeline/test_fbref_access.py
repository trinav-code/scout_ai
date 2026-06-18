"""
Test FBref accessibility and diagnose scraping issues.
Run this before attempting full data load.
"""

import requests
import time
from scrapers.fbref_scraper import FBrefScraper

def test_basic_access():
    """Test basic HTTP access to FBref."""
    print("="*60)
    print("Testing FBref Access")
    print("="*60)
    print()

    # Test 1: Basic HTTP request
    print("Test 1: Basic HTTP GET to FBref homepage...")
    try:
        response = requests.get(
            "https://fbref.com/en/",
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        if response.status_code == 200:
            print("✅ SUCCESS - FBref homepage accessible")
            print(f"   Status: {response.status_code}")
            print(f"   Content length: {len(response.text)} bytes")
        elif response.status_code == 403:
            print("❌ BLOCKED - Got 403 Forbidden")
            print("   Your IP appears to be blocked by FBref")
            print()
            print("   Solutions:")
            print("   1. Wait 30 minutes and try again")
            print("   2. Try from mobile hotspot or different WiFi")
            print("   3. Use VPN to change IP address")
            print("   4. Check if fbref.com works in your browser")
            return False
        else:
            print(f"⚠️  Unexpected status code: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

    print()
    time.sleep(2)

    # Test 2: Test with scraper's session
    print("Test 2: Testing with FBrefScraper session...")
    try:
        scraper = FBrefScraper(delay_seconds=5)

        if scraper.establish_session():
            print("✅ SUCCESS - Scraper session established")
        else:
            print("❌ FAILED - Could not establish scraper session")
            return False

    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

    print()
    time.sleep(3)

    # Test 3: Try to fetch a stats page
    print("Test 3: Fetching Premier League stats page...")
    try:
        url = "https://fbref.com/en/comps/9/2024-2025/stats/2024-2025-Premier-League-Stats"

        response = scraper.session.get(url, timeout=30)

        if response.status_code == 200:
            print("✅ SUCCESS - Stats page accessible")
            print(f"   Status: {response.status_code}")

            # Check if we got actual data
            if "Player" in response.text and "Squad" in response.text:
                print("✅ Page contains player data")
                return True
            else:
                print("⚠️  Page loaded but may not contain expected data")
                return False

        elif response.status_code == 403:
            print("❌ BLOCKED - Stats page returned 403")
            print("   Scraper is being blocked")
            return False
        else:
            print(f"⚠️  Unexpected status code: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

    return True


def main():
    """Run diagnostics."""
    print()
    print("FBref Scraping Diagnostics")
    print("="*60)
    print()
    print("This script will test if FBref is accessible and ready")
    print("for scraping. Run this BEFORE attempting data load.")
    print()

    success = test_basic_access()

    print()
    print("="*60)

    if success:
        print("✅ ALL TESTS PASSED")
        print()
        print("FBref is accessible and scraping should work.")
        print("You can now run: python data_pipeline/load_live_data.py")
        print()
        print("⚠️  Note: The full load will take 15-20 minutes")
        print("due to rate limiting (6-8 seconds between requests).")
    else:
        print("❌ TESTS FAILED")
        print()
        print("FBref is not accessible or blocking requests.")
        print()
        print("Recommendations:")
        print("  1. Wait 30 minutes before trying again")
        print("  2. Check if https://fbref.com works in your browser")
        print("  3. Try from a different network connection")
        print("  4. Use VPN if available")
        print()
        print("If still blocked:")
        print("  - Your IP may be temporarily banned (usually 1-2 hours)")
        print("  - FBref may have enhanced bot detection")
        print("  - Consider using sample data for testing first")

    print("="*60)
    print()


if __name__ == "__main__":
    main()
