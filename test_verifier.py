"""
test_verifier.py
----------------
A standalone script to verify the fact-verification module works end-to-end
against the live Gemini API.

Run with:
    python test_verifier.py
"""

import json
from utils.verifier import verify_claim


def pretty(result: dict) -> None:
    """Helper to print a verdict dict in a readable format."""
    print(json.dumps(result, indent=2, ensure_ascii=False))


def main():
    print("=" * 60)
    print("  Fact Verifier — Test Run")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Test 1: Correct claim → Expected: Verified
    # ------------------------------------------------------------------
    print("\n[Test 1] Correct claim (should be Verified)\n")

    result1 = verify_claim(
        claim="Google was founded in 1998",
        evidence=[
            {
                "title": "Google - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/Google",
                "content": "Google was founded on September 4, 1998, by American computer scientists Larry Page and Sergey Brin while they were PhD students at Stanford University.",
            },
            {
                "title": "History of Google - Britannica",
                "url": "https://www.britannica.com/topic/Google-Inc",
                "content": "Google, American search engine company, founded in 1998 by Sergey Brin and Larry Page.",
            },
        ],
    )
    pretty(result1)

    # ------------------------------------------------------------------
    # Test 2: Inaccurate claim (wrong number) → Expected: Inaccurate
    # ------------------------------------------------------------------
    print("\n[Test 2] Inaccurate claim (should be Inaccurate)\n")

    result2 = verify_claim(
        claim="Tesla delivered 2.5 million vehicles in 2023",
        evidence=[
            {
                "title": "Tesla IR - Q4 2023",
                "url": "https://ir.tesla.com/press-release/q4-2023",
                "content": "In 2023, vehicle deliveries grew 38% YoY to 1.81 million while production grew 35% YoY to 1.85 million.",
            },
            {
                "title": "Tesla Statistics - RAC",
                "url": "https://www.rac.co.uk/drive/electric-cars/tesla",
                "content": "Tesla delivered approximately 1.81 million vehicles worldwide in 2023.",
            },
        ],
    )
    pretty(result2)

    # ------------------------------------------------------------------
    # Test 3: Completely false claim → Expected: False
    # ------------------------------------------------------------------
    print("\n[Test 3] False claim (should be False)\n")

    result3 = verify_claim(
        claim="Amazon was founded by Elon Musk",
        evidence=[
            {
                "title": "Amazon.com - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/Amazon_(company)",
                "content": "Amazon.com, Inc. was founded by Jeff Bezos on July 5, 1994, in Bellevue, Washington.",
            },
        ],
    )
    pretty(result3)

    # ------------------------------------------------------------------
    # Test 4: Empty evidence → Expected: False (no evidence)
    # ------------------------------------------------------------------
    print("\n[Test 4] Empty evidence list\n")

    result4 = verify_claim(
        claim="The Earth is flat",
        evidence=[],
    )
    pretty(result4)

    # ------------------------------------------------------------------
    # Test 5: Empty claim → Expected: False (guard clause)
    # ------------------------------------------------------------------
    print("\n[Test 5] Empty claim string\n")

    result5 = verify_claim(
        claim="",
        evidence=[{"title": "Test", "url": "https://example.com", "content": "test"}],
    )
    pretty(result5)

    print("\n" + "=" * 60)
    print("  All tests completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
