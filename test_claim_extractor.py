"""
test_claim_extractor.py
-----------------------
A standalone script to manually verify that claim extraction works end-to-end
against the live Gemini API.

Run with:
    python test_claim_extractor.py
"""

from utils.claim_extractor import extract_claims

# ---------------------------------------------------------------------------
# Sample text that mimics what might be extracted from a real PDF report.
# It contains a mix of verifiable facts, opinions, and marketing language
# so we can confirm the model filters correctly.
# ---------------------------------------------------------------------------

SAMPLE_TEXT = """
Google was founded on September 4, 1998, by Larry Page and Sergey Brin
while they were PhD students at Stanford University. As of 2024, Alphabet
(Google's parent company) reported annual revenue of $307 billion.

India currently has over 900 million internet users, making it the second
largest online market after China. The country's digital payments volume
crossed 13 billion transactions in March 2024 through UPI alone.

OpenAI launched ChatGPT in November 2022. By 2025, the company reported
500 million weekly active users. OpenAI was valued at $300 billion after
its latest funding round.

Tesla delivered 1.79 million vehicles globally in 2023. The Model Y was
the best-selling car in the world that year. Tesla's Gigafactory in
Shanghai has an annual production capacity of over 950,000 vehicles.

Python is an amazing and revolutionary language that will change everything.
The future of AI is incredibly bright and limitless. Our product is the
best in the market with world-class performance.
"""


def main():
    print("=" * 60)
    print("  Claim Extractor — Test Run")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Test 1: Normal extraction from sample text
    # ------------------------------------------------------------------
    print("\n[Test 1] Extracting claims from sample text...\n")
    claims = extract_claims(SAMPLE_TEXT)

    if claims:
        for i, claim in enumerate(claims, start=1):
            print(f"  {i}. {claim}")
    else:
        print("  No claims extracted (check API key and connectivity).")

    # ------------------------------------------------------------------
    # Test 2: Empty text input (should return an empty list gracefully)
    # ------------------------------------------------------------------
    print("\n[Test 2] Empty text input...")
    empty_claims = extract_claims("")
    print(f"  Result: {empty_claims}  (expected: [])")

    # ------------------------------------------------------------------
    # Test 3: Whitespace-only input
    # ------------------------------------------------------------------
    print("\n[Test 3] Whitespace-only input...")
    ws_claims = extract_claims("     \n\n   ")
    print(f"  Result: {ws_claims}  (expected: [])")

    print("\n" + "=" * 60)
    print("  All tests completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
