"""
test_search.py
--------------
A standalone script to verify that the Tavily search module works end-to-end
against the live API.

Run with:
    python test_search.py
"""

from utils.search import search_claim


def main():
    print("=" * 60)
    print("  Tavily Search — Test Run")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Test 1: Normal search with a verifiable factual claim
    # ------------------------------------------------------------------
    print("\n[Test 1] Searching for a factual claim...\n")
    results = search_claim("Google was founded in 1998")

    if results:
        for i, r in enumerate(results, start=1):
            print(f"  Result {i}:")
            print(f"    Title:   {r['title']}")
            print(f"    URL:     {r['url']}")
            print(f"    Content: {r['content'][:150]}...")
            print()
    else:
        print("  No results returned (check API key and connectivity).")

    # ------------------------------------------------------------------
    # Test 2: Empty claim (should return an empty list)
    # ------------------------------------------------------------------
    print("[Test 2] Empty claim input...")
    empty_results = search_claim("")
    print(f"  Result: {empty_results}  (expected: [])")

    # ------------------------------------------------------------------
    # Test 3: Whitespace-only claim
    # ------------------------------------------------------------------
    print("\n[Test 3] Whitespace-only claim...")
    ws_results = search_claim("     ")
    print(f"  Result: {ws_results}  (expected: [])")

    # ------------------------------------------------------------------
    # Test 4: A second factual claim to confirm consistency
    # ------------------------------------------------------------------
    print("\n[Test 4] Searching for another claim...\n")
    results2 = search_claim("Tesla delivered 1.79 million vehicles in 2023")

    if results2:
        for i, r in enumerate(results2, start=1):
            print(f"  Result {i}:")
            print(f"    Title:   {r['title']}")
            print(f"    URL:     {r['url']}")
            print(f"    Content: {r['content'][:150]}...")
            print()
    else:
        print("  No results returned.")

    print("=" * 60)
    print("  All tests completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
