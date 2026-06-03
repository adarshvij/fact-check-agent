import os
import json
import re
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file at module import time
load_dotenv()

# ---------------------------------------------------------------------------
# Prompt template
# ---------------------------------------------------------------------------
# This prompt turns Gemini into a strict fact-verification judge.
# Key design decisions:
#   - We define exactly three verdict categories with clear criteria.
#   - We demand JSON-only output so the response is machine-parseable.
#   - We include the confidence score to surface model certainty.
#   - We ask for a corrected fact when the claim is wrong, giving the
#     user actionable information rather than just a "False" label.

VERIFICATION_PROMPT = """You are a fact-verification engine.

Your task: compare the CLAIM against the EVIDENCE and produce a verdict.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Instructions:
1. Analyze the claim against ALL provided evidence.
2. Classify the claim into exactly ONE category:

   - "Verified"   -> The claim is fully supported by the evidence.
   - "Inaccurate" -> The claim is partially correct but contains wrong numbers,
                      dates, names, or is outdated.
   - "False"      -> The claim is directly contradicted by evidence,
                      or there is no supporting evidence at all.

3. Provide a clear reason for your verdict.
4. If the claim is Inaccurate or False, provide the corrected fact based on
   the evidence.  If the claim is Verified, set correct_fact to an empty string.
5. Assign a confidence score between 0 and 100.

Return ONLY a valid JSON object with no additional text, using this exact schema:
{{
    "status": "Verified" | "Inaccurate" | "False",
    "reason": "<one-to-two sentence explanation>",
    "correct_fact": "<corrected fact or empty string>",
    "confidence": <integer 0-100>
}}
"""


def verify_claim(claim: str, evidence: list) -> dict:
    """
    Compares a factual claim against web evidence using Gemini 2.5 Flash
    and returns a structured verification verdict.

    Args:
        claim (str):     A single factual claim to verify.
        evidence (list): A list of evidence dicts, each containing
                         "title", "url", and "content" keys.

    Returns:
        dict: A verdict dictionary with keys:
              - claim         (str) : The original claim text.
              - status        (str) : "Verified", "Inaccurate", or "False".
              - reason        (str) : Explanation for the verdict.
              - correct_fact  (str) : Corrected fact (empty if Verified).
              - confidence    (int) : 0–100 confidence score.
    """

    # ------------------------------------------------------------------
    # Guard clause 1: empty / whitespace-only claim
    # ------------------------------------------------------------------
    if not claim or not claim.strip():
        return _error_result(
            claim or "",
            "No claim provided for verification.",
        )

    # ------------------------------------------------------------------
    # Guard clause 2: empty evidence list
    # ------------------------------------------------------------------
    # If we have no evidence at all, we cannot verify anything — default
    # to "False" with a clear reason rather than hallucinating.
    if not evidence:
        return {
            "claim": claim,
            "status": "False",
            "reason": "No supporting evidence was found for this claim.",
            "correct_fact": "",
            "confidence": 0,
        }

    # ------------------------------------------------------------------
    # Guard clause 3: missing API key
    # ------------------------------------------------------------------
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return _error_result(claim, "GEMINI_API_KEY not found in environment.")

    try:
        # --------------------------------------------------------------
        # 1. Format the evidence into a readable block for the prompt
        # --------------------------------------------------------------
        evidence_text = _format_evidence(evidence)

        # --------------------------------------------------------------
        # 2. Build the prompt
        # --------------------------------------------------------------
        prompt = VERIFICATION_PROMPT.format(
            claim=claim,
            evidence=evidence_text,
        )

        # --------------------------------------------------------------
        # 3. Call Gemini 2.5 Flash
        # --------------------------------------------------------------
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        # --------------------------------------------------------------
        # 4. Extract and parse the response
        # --------------------------------------------------------------
        raw = response.text
        if not raw or not raw.strip():
            return _error_result(claim, "Gemini returned an empty response.")

        verdict = _parse_verdict(raw)

        # Attach the original claim to the result
        verdict["claim"] = claim

        print(f"[Verifier] {claim[:60]}... -> {verdict['status']} "
              f"({verdict['confidence']}%)")
        return verdict

    except Exception as e:
        print(f"[Verifier] API error: {e}")
        return _error_result(claim, f"Verification failed: {str(e)}")


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _format_evidence(evidence: list) -> str:
    """
    Converts the list of evidence dicts into a numbered, human-readable
    text block that will be injected into the prompt.

    Example output:
        [1] Google - Wikipedia (https://en.wikipedia.org/wiki/Google)
        Google was founded in September 1998 by Larry Page and Sergey Brin...

    Args:
        evidence (list): List of dicts with "title", "url", "content".

    Returns:
        str: Formatted evidence string.
    """
    blocks = []
    for i, item in enumerate(evidence, start=1):
        title   = item.get("title", "No title")
        url     = item.get("url", "")
        content = item.get("content", "No content available")
        blocks.append(f"[{i}] {title} ({url})\n{content}")
    return "\n\n".join(blocks)


def _parse_verdict(raw: str) -> dict:
    """
    Robustly parses a JSON verdict object from Gemini's response.

    Handles:
    - Clean JSON responses
    - Responses wrapped in Markdown code fences (```json ... ```)
    - Malformed responses (falls back to a safe default)

    Args:
        raw (str): The raw text returned by Gemini.

    Returns:
        dict: Parsed verdict with status, reason, correct_fact, confidence.
    """

    # Strip Markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip()
    cleaned = cleaned.rstrip("`").strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: try to extract a JSON object from the text
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
            except json.JSONDecodeError:
                print("[Verifier] Failed to parse Gemini response as JSON.")
                return _default_verdict("Could not parse verification response.")
        else:
            print("[Verifier] No JSON object found in Gemini response.")
            return _default_verdict("Could not parse verification response.")

    # Validate and sanitize the parsed output
    return _sanitize_verdict(parsed)


def _sanitize_verdict(parsed: dict) -> dict:
    """
    Ensures the parsed verdict conforms to the expected schema.
    Corrects out-of-range confidence, normalises status values, and
    fills in missing keys with safe defaults.

    Args:
        parsed (dict): Raw parsed JSON from Gemini.

    Returns:
        dict: Clean, validated verdict dictionary.
    """

    # Allowed status values (case-insensitive matching)
    valid_statuses = {"verified", "inaccurate", "false"}

    # Normalise the status field
    raw_status = str(parsed.get("status", "")).strip().capitalize()
    if raw_status.lower() not in valid_statuses:
        raw_status = "False"

    # Clamp confidence to [0, 100]
    try:
        confidence = int(parsed.get("confidence", 0))
    except (ValueError, TypeError):
        confidence = 0
    confidence = max(0, min(100, confidence))

    return {
        "status":       raw_status,
        "reason":       str(parsed.get("reason", "No reason provided.")),
        "correct_fact": str(parsed.get("correct_fact", "")),
        "confidence":   confidence,
    }


def _default_verdict(reason: str) -> dict:
    """Returns a safe fallback verdict when parsing fails."""
    return {
        "status": "False",
        "reason": reason,
        "correct_fact": "",
        "confidence": 0,
    }


def _error_result(claim: str, reason: str) -> dict:
    """Returns a full error result dict including the claim field."""
    return {
        "claim": claim,
        "status": "False",
        "reason": reason,
        "correct_fact": "",
        "confidence": 0,
    }
