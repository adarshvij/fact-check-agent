import streamlit as st
import pandas as pd

from utils.pdf_reader import extract_text_from_pdf
from utils.claim_extractor import extract_claims
from utils.search import search_claim
from utils.verifier import verify_claim

# ──────────────────────────────────────────────────────────────────────
# Page configuration (must be the first Streamlit call)
# ──────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fact-Check Agent",
    page_icon="🔍",
    layout="centered",
)

# ──────────────────────────────────────────────────────────────────────
# Custom CSS for a clean, professional look
# ──────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Global font & background ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Header area ── */
    .hero-title {
        font-size: 2.6rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.15rem;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #71717a;
        margin-bottom: 1.8rem;
    }

    /* ── Results table tweaks ── */
    .stDataFrame thead th {
        background-color: #6366f1 !important;
        color: white !important;
        font-weight: 600;
    }

    /* ── Stat cards row ── */
    .stat-card {
        background: #f8f8fc;
        border: 1px solid #e4e4e7;
        border-radius: 12px;
        padding: 18px 16px;
        text-align: center;
    }
    .stat-card h2 { margin: 0; font-size: 1.9rem; font-weight: 700; }
    .stat-card p  { margin: 4px 0 0; font-size: 0.85rem; color: #71717a; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────
# Page header
# ──────────────────────────────────────────────────────────────────────
st.markdown('<p class="hero-title">🔍 Fact-Check Agent</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-subtitle">'
    "Upload a PDF document and let AI extract claims, search for evidence, "
    "and verify each fact — all in one click."
    "</p>",
    unsafe_allow_html=True,
)

st.divider()

# ──────────────────────────────────────────────────────────────────────
# PDF uploader
# ──────────────────────────────────────────────────────────────────────
st.markdown("#### 📄 Upload your document")
uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"],
    help="Only PDF files are supported.",
)

# ──────────────────────────────────────────────────────────────────────
# Run Fact Check button & pipeline
# ──────────────────────────────────────────────────────────────────────
run_btn = st.button("🚀  Run Fact Check", use_container_width=True, type="primary")

if run_btn:
    # ── Guard: no file uploaded ──────────────────────────────────────
    if uploaded_file is None:
        st.warning("⚠️ Please upload a PDF file before running the fact check.")
        st.stop()

    # ================================================================
    # STEP 1 — Extract text from the PDF
    # ================================================================
    with st.spinner("📖  Extracting text from the PDF…"):
        text = extract_text_from_pdf(uploaded_file)

    if text.startswith("Error:"):
        st.error(f"**PDF Extraction Failed:** {text}")
        st.stop()

    st.success("✅  Text extracted successfully!")

    # ================================================================
    # STEP 2 — Extract verifiable claims
    # ================================================================
    with st.spinner("🧠  Identifying verifiable claims…"):
        claims = extract_claims(text)

    if not claims:
        st.info(
            "ℹ️ No verifiable claims were found in this document. "
            "The PDF might contain only opinions, images, or non-factual content."
        )
        st.stop()

    st.success(f"✅  Found **{len(claims)}** verifiable claim(s).")

    # ================================================================
    # STEP 3 — Search & verify each claim
    # ================================================================
    results: list[dict] = []

    progress_bar = st.progress(0, text="Verifying claims…")
    status_area = st.empty()

    for idx, claim in enumerate(claims):
        progress = (idx + 1) / len(claims)
        status_area.markdown(
            f"🔎  **Claim {idx + 1}/{len(claims)}:** {claim[:90]}{'…' if len(claim) > 90 else ''}"
        )

        try:
            # 3-a  Search for evidence
            evidence = search_claim(claim)

            # 3-b  Verify the claim against the evidence
            result = verify_claim(claim, evidence)

            results.append(result)

        except Exception as exc:
            # Graceful per-claim error handling
            results.append(
                {
                    "claim": claim,
                    "status": "Error",
                    "confidence": 0,
                    "reason": f"Processing failed: {exc}",
                    "correct_fact": "",
                }
            )

        progress_bar.progress(progress, text=f"Verified {idx + 1} of {len(claims)} claims")

    # Clean up progress widgets
    progress_bar.empty()
    status_area.empty()

    # ================================================================
    # STEP 4 — Store results in a DataFrame
    # ================================================================
    df = pd.DataFrame(results)

    # Ensure column order & human-friendly names
    column_map = {
        "claim": "Claim",
        "status": "Status",
        "confidence": "Confidence",
        "reason": "Reason",
        "correct_fact": "Correct Fact",
    }
    df = df.rename(columns=column_map)
    display_cols = [c for c in column_map.values() if c in df.columns]
    df = df[display_cols]

    # ================================================================
    # STEP 5 — Display results
    # ================================================================
    st.divider()
    st.markdown("### 📊 Fact-Check Results")

    # ── Summary stat cards ───────────────────────────────────────────
    total = len(df)
    verified = int((df["Status"] == "Verified").sum())
    inaccurate = int((df["Status"] == "Inaccurate").sum())
    false_count = int((df["Status"] == "False").sum())

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="stat-card"><h2>{total}</h2><p>Total Claims</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="stat-card"><h2 style="color:#22c55e">{verified}</h2>'
            f'<p>Verified</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="stat-card"><h2 style="color:#f59e0b">{inaccurate}</h2>'
            f'<p>Inaccurate</p></div>',
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f'<div class="stat-card"><h2 style="color:#ef4444">{false_count}</h2>'
            f'<p>False</p></div>',
            unsafe_allow_html=True,
        )

    st.write("")  # spacer

    # ── Results table ────────────────────────────────────────────────
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Confidence": st.column_config.ProgressColumn(
                "Confidence",
                help="AI confidence in the verdict (0–100)",
                min_value=0,
                max_value=100,
                format="%d%%",
            ),
            "Status": st.column_config.TextColumn("Status", width="small"),
            "Claim": st.column_config.TextColumn("Claim", width="large"),
            "Reason": st.column_config.TextColumn("Reason", width="large"),
            "Correct Fact": st.column_config.TextColumn("Correct Fact", width="medium"),
        },
    )

    # ── CSV download ─────────────────────────────────────────────────
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥  Download Results as CSV",
        data=csv_data,
        file_name="fact_check_results.csv",
        mime="text/csv",
    )

    st.success("🎉  Fact-check complete!")
