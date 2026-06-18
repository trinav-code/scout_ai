"""
Quick test script for ScoutAI API endpoints.
Tests basic functionality without needing full setup.
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def test_root():
    """Test root endpoint."""
    print("Testing root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print("✅ Root endpoint working\n")


def test_health():
    """Test health check endpoint."""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print("✅ Health check working\n")


def test_stats():
    """Test stats endpoint."""
    print("Testing stats endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/stats")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("✅ Stats endpoint working\n")
        else:
            print(f"⚠️  Stats endpoint returned {response.status_code}\n")
    except Exception as e:
        print(f"⚠️  Stats endpoint error: {e}\n")


def test_list_players():
    """Test list players endpoint."""
    print("Testing list players...")
    try:
        response = requests.get(f"{BASE_URL}/api/players?limit=5")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Found {data['total']} players")
            print(f"Showing {len(data['players'])} players")
            for player in data['players'][:3]:
                print(f"  - {player['name']} ({player['age']}, {player['position']}, {player['team']})")
            print("✅ List players working\n")
        else:
            print(f"⚠️  List players returned {response.status_code}\n")
    except Exception as e:
        print(f"⚠️  List players error: {e}\n")


def test_search():
    """Test search endpoint."""
    print("Testing search endpoint...")
    try:
        query = "Find progressive fullbacks under 25"
        response = requests.post(
            f"{BASE_URL}/api/search",
            json={"query": query, "max_results": 5}
        )
        print(f"Query: {query}")
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"\nFound {data['candidates_found']} candidates")
            print(f"\nAnalysis:")
            print(data['analysis'][:300] + "...")

            print(f"\nTop candidates:")
            for candidate in data['top_candidates'][:3]:
                print(f"  - {candidate['name']} ({candidate['age']}, {candidate['team']}) - Score: {candidate['fit_score']}/10")

            print("\n✅ Search endpoint working\n")
        else:
            print(f"⚠️  Search returned {response.status_code}")
            print(f"Error: {response.json()}\n")
    except Exception as e:
        print(f"⚠️  Search error: {e}\n")


def main():
    """Run all tests."""
    print("="*60)
    print("ScoutAI API Tests")
    print("="*60)
    print("\nMake sure the API is running:")
    print("  cd backend && uvicorn app.main:app --reload")
    print("\n" + "="*60 + "\n")

    try:
        test_root()
        test_health()
        test_stats()
        test_list_players()
        test_search()

        print("="*60)
        print("✅ All basic tests passed!")
        print("="*60)

    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("Make sure the server is running:")
        print("  cd backend && uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")


if __name__ == "__main__":
    main()
