import os
import json
import re
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file at module import time
# This makes GEMINI_API_KEY available via os.getenv()
load_dotenv()

# ---------------------------------------------------------------------------
# Prompt template
# ---------------------------------------------------------------------------
# This system prompt instructs Gemini to behave as a strict fact-extraction
# engine.  Key design decisions:
#   - We ask for a JSON array so the response is machine-parseable.
#   - We explicitly list the categories we care about (statistics, dates, etc.)
#   - We explicitly tell it what to IGNORE (opinions, marketing fluff).
#   - We cap output to avoid runaway token usage on very long documents.

CLAIM_EXTRACTION_PROMPT = """You are a fact-extraction engine.

Given the following text, extract ONLY verifiable factual claims.

Focus on:
- Statistics and numerical data
- Dates and historical events
- Financial figures (revenue, funding, valuations)
- Technical claims (performance benchmarks, specifications)
- Quantifiable statements (user counts, market share, growth rates)

Ignore:
- Opinions and subjective statements
- Marketing language and promotional content
- Generic or vague statements that cannot be verified
- Predictions or future projections

Rules:
- Each claim must be a single, self-contained sentence.
- Each claim must be independently verifiable.
- Do NOT add any claims that are not present in the text.
- Return a maximum of 20 claims.
- Return ONLY a valid JSON array of strings with no additional text.

Example output format:
["Google was founded in 1998", "India has 900 million internet users"]

Text to analyze:
{text}
"""


def extract_claims(text: str) -> list[str]:
    """
    Sends the provided text to Google Gemini 2.5 Flash and returns a list of
    extracted factual claims.

    Args:
        text (str): The raw text extracted from a PDF (or any source).

    Returns:
        list[str]: A Python list of factual claim strings.
                   Returns an empty list if no claims are found or on error.
    """

    # ------------------------------------------------------------------
    # Guard clause 1: empty / whitespace-only input
    # ------------------------------------------------------------------
    if not text or not text.strip():
        print("[ClaimExtractor] Received empty text. Nothing to extract.")
        return []

    # ------------------------------------------------------------------
    # Guard clause 2: missing API key
    # ------------------------------------------------------------------
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[ClaimExtractor] Error: GEMINI_API_KEY not found in environment.")
        return []

    try:
        # --------------------------------------------------------------
        # 1. Create a Gemini client using the google-genai SDK
        # --------------------------------------------------------------
        # The google.genai.Client is the recommended interface for the
        # google-genai package (distinct from the older google-generativeai).
        client = genai.Client(api_key=api_key)

        # --------------------------------------------------------------
        # 2. Build the prompt by injecting the user-supplied text
        # --------------------------------------------------------------
        prompt = CLAIM_EXTRACTION_PROMPT.format(text=text)

        # --------------------------------------------------------------
        # 3. Call the Gemini 2.5 Flash model
        # --------------------------------------------------------------
        # generate_content sends a single user turn and returns a
        # GenerateContentResponse object.
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        # --------------------------------------------------------------
        # 4. Extract the raw text from the response
        # --------------------------------------------------------------
        raw_response = response.text

        if not raw_response or not raw_response.strip():
            print("[ClaimExtractor] Gemini returned an empty response.")
            return []

        # --------------------------------------------------------------
        # 5. Parse the JSON array from the response
        # --------------------------------------------------------------
        claims = _parse_claims(raw_response)

        print(f"[ClaimExtractor] Extracted {len(claims)} claim(s).")
        return claims

    except Exception as e:
        # Catch-all: network errors, auth errors, quota errors, etc.
        print(f"[ClaimExtractor] API error: {e}")
        return []


def _parse_claims(raw: str) -> list[str]:
    """
    Robustly parses a JSON array of strings from Gemini's response.

    Gemini sometimes wraps the array in a Markdown code fence like:
        ```json
        ["claim1", "claim2"]
        ```
    This helper strips that away before parsing.

    Args:
        raw (str): The raw text returned by Gemini.

    Returns:
        list[str]: Parsed list of claim strings, or [] on failure.
    """

    # Strip Markdown code fences if present (```json ... ``` or ``` ... ```)
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip()
    cleaned = cleaned.rstrip("`").strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        # Last resort: try to find any JSON array embedded in the text
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
            except json.JSONDecodeError:
                print("[ClaimExtractor] Failed to parse Gemini response as JSON.")
                return []
        else:
            print("[ClaimExtractor] No JSON array found in Gemini response.")
            return []

    # Validate structure: must be a list of strings
    if not isinstance(parsed, list):
        print("[ClaimExtractor] Parsed result is not a list.")
        return []

    # Filter out any non-string entries and empty strings
    claims = [str(item).strip() for item in parsed if item and str(item).strip()]
    return claims
