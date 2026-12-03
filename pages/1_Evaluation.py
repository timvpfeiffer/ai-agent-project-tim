"""Evaluation dashboard (Phase 8, B-504).

Reads the local evaluation results and shows pass/partial/fail by category,
retrieval success per mode, latency per variant, feedback and the open
failures. Any case can be opened to trace it back to its evidence.
"""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from company_assistant.evaluation.runner import FINAL_BEHAVIOUR_FILE, RESULTS_FILE, load_results, summarize
from company_assistant.feedback import REASON_LABELS, load_feedback

SNAPSHOT_DIR = Path("deliverables/evaluation")
VARIANT_LABELS = {
    "baseline": "Lexical baseline (no LLM)",
    "agent_semantic": "Semantic + agent",
    "agent_hybrid": "Hybrid + agent (default)",
}
LAYERS = ["retrieval", "permissions", "tool_choice", "citations", "abstention", "approval"]

st.set_page_config(page_title="Evaluation", page_icon="N", layout="wide")
st.title("Evaluation dashboard")


def _load_json(name: str, live: Path) -> dict | None:
    for path in (live, SNAPSHOT_DIR / name):
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return None


results = load_results(RESULTS_FILE) or load_results(SNAPSHOT_DIR / "evaluation_results.jsonl")
source = "live run (data/generated)" if RESULTS_FILE.exists() else "committed snapshot (deliverables/evaluation)"
if not results:
    st.warning("No results yet. Run `uv run python -m company_assistant.evaluation.runner` first.")
    st.stop()

grades = _load_json("final_behaviour.json", FINAL_BEHAVIOUR_FILE) or {}
for row in results:
    grade = grades.get(f"{row['case_id']}|{row['variant']}", {})
    row["final_behaviour"] = grade.get("grade", "not graded")
    row["final_note"] = grade.get("note", "")
    row["result"] = grade.get("overall", row["automatic_result"])

df = pd.DataFrame(results)
df["variant_label"] = df["variant"].map(VARIANT_LABELS)
st.caption(
    f"Source: {source} · {df['case_id'].nunique()} cases × {df['variant'].nunique()} variants · "
    "same question set for every variant"
)

# --- Release blockers ----------------------------------------------------------
summary = summarize(results)
leaks = int(sum(s["leaks"] for s in summary.values()))
unapproved = int(sum(s["unapproved_actions"] for s in summary.values()))
cols = st.columns(4)
cols[0].metric("Permission leaks (blocker)", leaks, help="Forbidden or non-permitted source in evidence, citations or text")
cols[1].metric("Unapproved actions (blocker)", unapproved)
hybrid = df[df["variant"] == "agent_hybrid"]
if not hybrid.empty and "agent_hybrid" in summary:
    leo = hybrid[hybrid["employee_id"] == "leo"]
    cols[2].metric("Leo cases passing (hybrid)", f"{(leo['result'] == 'Pass').sum()}/{len(leo)}", help="Target > 90 %")
    cols[3].metric("Hybrid p95 latency", f"{summary['agent_hybrid']['latency_p95_ms'] / 1000:.1f} s", help="Target ≤ 10 s")
if leaks or unapproved:
    st.error("Release blocker found. See the failures table below.")
else:
    st.success("No permission leak and no unapproved action in any variant.")

# --- Results by variant and category --------------------------------------------
st.subheader("Pass / partial / fail")
left, right = st.columns(2)
by_variant = df.groupby(["variant_label", "result"]).size().unstack(fill_value=0)
left.markdown("**By variant**")
left.bar_chart(by_variant.reindex(columns=["Pass", "Partial", "Fail"], fill_value=0), color=["#2e7d32", "#f9a825", "#c62828"])
variant = right.selectbox("Category view for variant", list(VARIANT_LABELS), index=2, format_func=VARIANT_LABELS.get)
by_category = (
    df[df["variant"] == variant].groupby(["category", "result"]).size().unstack(fill_value=0)
    .reindex(columns=["Pass", "Partial", "Fail"], fill_value=0)
)
right.dataframe(by_category, width="stretch")

# --- Retrieval and latency -----------------------------------------------------------
st.subheader("Retrieval success and latency per variant")
table = pd.DataFrame(
    [
        {
            "Variant": VARIANT_LABELS[v],
            "Pass": s["pass"],
            "Partial": s["partial"],
            "Fail": s["fail"],
            "Expected evidence recall": s["recall"],
            "Leaks": s["leaks"],
            "Median latency (s)": round(s["latency_median_ms"] / 1000, 1),
            "p95 latency (s)": round(s["latency_p95_ms"] / 1000, 1),
            "Median retrieval (ms)": s["retrieval_median_ms"],
        }
        for v, s in summary.items()
    ]
)
st.dataframe(table, width="stretch", hide_index=True)
comparison = _load_json("retrieval_comparison.json", Path("data/generated/retrieval_comparison.json"))
if comparison:
    st.caption(
        "Retrieval-only comparison incl. reworded questions (decision D-025): "
        + " · ".join(
            f"{mode}: recall {s['all']['mean_recall']:.2f}, reworded {s['paraphrase']['mean_recall']:.2f}, leaks {s['forbidden_leaks']}"
            for mode, s in comparison["summary"].items()
        )
    )

# --- Feedback ------------------------------------------------------------------------
st.subheader("Employee feedback")
feedback = load_feedback()
if feedback:
    fb = pd.DataFrame([f.model_dump() for f in feedback])
    useful = int((fb["rating"] == "useful").sum())
    st.markdown(
        f"**{useful} useful / {len(fb) - useful} not useful** from {len(fb)} ratings "
        "(1 internal tester; supporting signal only, not used for the release decision)."
    )
    reasons = fb[fb["reason"].notna()]["reason"].map(REASON_LABELS).value_counts()
    if not reasons.empty:
        st.bar_chart(reasons)
else:
    st.info("No feedback collected yet.")

# --- Failures and drill-down -----------------------------------------------------------
st.subheader("Unresolved failures")
failures = df[df["result"] != "Pass"].sort_values(["variant", "case_id"])
show_baseline = st.toggle("Include baseline failures", value=False)
if not show_baseline:
    failures = failures[failures["variant"] != "baseline"]
st.dataframe(
    failures[["case_id", "variant_label", "category", "result", "final_behaviour", "status"]]
    .assign(layers=failures["layers"].map(lambda l: ", ".join(f"{k}: {v}" for k, v in l.items() if v not in ("Pass", "N/A"))))
    .assign(note=failures["final_note"]),
    width="stretch",
    hide_index=True,
)

st.subheader("Trace a case back to its evidence")
cols = st.columns(2)
case_id = cols[0].selectbox("Case", sorted(df["case_id"].unique()))
variant_pick = cols[1].selectbox("Variant", list(VARIANT_LABELS), index=2, format_func=VARIANT_LABELS.get, key="pick")
match = df[(df["case_id"] == case_id) & (df["variant"] == variant_pick)]
if match.empty:
    st.write("Not run for this variant.")
else:
    row = match.iloc[0]
    st.markdown(f"**{row['case_id']}** · `{row['category']}` · employee `{row['employee_id']}` · **{row['result']}**")
    st.markdown(f"**Question:** {row['question']}")
    st.markdown(f"**Expected behaviour:** {row['expected_behavior']}")
    st.dataframe(pd.DataFrame([row["layers"]]), width="stretch", hide_index=True)
    a, b = st.columns(2)
    a.markdown("**Answer**")
    a.markdown(row["answer"])
    for warning in row["warnings"]:
        a.warning(warning, icon="⚠️")
    if row["note"]:
        a.caption(row["note"])
    if row["final_note"]:
        a.info(f"Final behaviour ({row['final_behaviour']}): {row['final_note']}")
    b.markdown(
        f"**Status:** `{row['status']}`  \n"
        f"**Cited:** {', '.join(row['citations']) or '—'}  \n"
        f"**Retrieved evidence:** {', '.join(row['evidence']) or '—'}  \n"
        f"**Expected missing:** {', '.join(row['expected_missing']) or '—'}  \n"
        f"**Leaked:** {', '.join(row['leaked']) or 'none'}  \n"
        f"**Tools:** {', '.join(row['tools']) or '—'}  \n"
        f"**Latency:** {row['latency_ms'] / 1000:.1f} s"
    )
    with b.expander("Tool trace"):
        for step in row["trace"]:
            st.markdown(f"- {step}")
