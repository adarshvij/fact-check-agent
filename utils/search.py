import os
from dotenv import load_dotenv
from tavily import TavilyClient

# Load environment variables from .env file at module import time
# This makes TAVILY_API_KEY available via os.getenv()
load_dotenv()


def search_claim(claim: str) -> list[dict]:
    """
    Searches the live web for evidence related to a single factual claim
    using the Tavily Search API.

    Args:
        claim (str): A single factual claim to search for
                     (e.g. "Google was founded in 1998").

    Returns:
        list[dict]: A list of up to 5 evidence dictionaries, each containing:
                    - "title"   : The title of the source page.
                    - "url"     : The URL of the source.
                    - "content" : A relevant text snippet from the source.
                    Returns an empty list on error or if no results are found.
    """

    # ------------------------------------------------------------------
    # Guard clause 1: empty / whitespace-only claim
    # ------------------------------------------------------------------
    if not claim or not claim.strip():
        print("[Search] Received empty claim. Nothing to search.")
        return []

    # ------------------------------------------------------------------
    # Guard clause 2: missing API key
    # ------------------------------------------------------------------
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("[Search] Error: TAVILY_API_KEY not found in environment.")
        return []

    try:
        # --------------------------------------------------------------
        # 1. Create a Tavily client with the API key
        # --------------------------------------------------------------
        # The TavilyClient from the official tavily-python SDK handles
        # authentication, request formatting, and response parsing.
        client = TavilyClient(api_key=api_key)

        # --------------------------------------------------------------
        # 2. Execute the search
        # --------------------------------------------------------------
        # Parameters:
        #   query          – the claim text to search for
        #   max_results    – cap at 5 evidence sources to stay focused
        #   search_depth   – "basic" is fast and sufficient for fact-checking;
        #                    use "advanced" if deeper results are needed later
        #   include_answer – False because we only want raw source evidence,
        #                    not Tavily's AI-generated answer
        response = client.search(
            query=claim,
            max_results=5,
            search_depth="basic",
            include_answer=False,
        )

        # --------------------------------------------------------------
        # 3. Extract the results list from the response
        # --------------------------------------------------------------
        # The Tavily response is a dict with a "results" key containing
        # a list of result objects. Each result has many fields; we only
        # keep the three we need: title, url, content.
        raw_results = response.get("results", [])

        if not raw_results:
            print(f"[Search] No results found for: {claim[:80]}...")
            return []

        # --------------------------------------------------------------
        # 4. Build clean, structured output
        # --------------------------------------------------------------
        # We extract only the fields we need, applying .get() with
        # fallback defaults so a missing key never causes a crash.
        evidence = []
        for result in raw_results:
            evidence.append({
                "title":   result.get("title", "No title"),
                "url":     result.get("url", ""),
                "content": result.get("content", "No content available"),
            })

        print(f"[Search] Found {len(evidence)} result(s) for: {claim[:80]}...")
        return evidence

    except Exception as e:
        # Catch-all: network errors, auth failures, rate limits, etc.
        print(f"[Search] API error: {e}")
        return []
