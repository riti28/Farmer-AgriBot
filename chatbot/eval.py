"""
Evaluate the shared "Ask AgriBot" chatbot on the combined corpus (IPM + soil + water + climate notes).

eval/questions.csv: 52 IPM questions (from ipm/eval), 32 soil, 30 water, 30 climate questions
(textbook wording and everyday farmer wording) + 10 off-topic questions that must be refused.

Metrics (per module and overall):
  Hit@3    = answerable questions where a correct note is in the top 3 results
  Answered = answerable questions that got an answer (not "Not in my documents")
  Refused  = off-topic questions that were correctly refused
  Grounded = answer cites a correct note AND contains the key fact (answer_keyword, "|" = any of),
             or, for an off-topic question, the bot refuses
It also sweeps the threshold to show how answered/refused change (used to re-tune THRESHOLD).
No LLM is used (the no-key path is always tested).

Output: eval/results.md      Run: python chatbot/eval.py
"""
import os
import sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))          # repo root, so "chatbot" can be imported
os.environ.pop("GROQ_API_KEY", None)
from chatbot import rag


def md_table(df):
    """Small markdown table writer (no extra package needed)."""
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.values]
    return "\n".join(lines)


def grade(row):
    """Score one question with the current rag.THRESHOLD."""
    result = rag.answer(row["question"])
    top3 = [h["doc_id"] for h in rag.search(row["question"])]
    expected = row["expected_doc_ids"].split("|")
    if expected == ["none"]:
        return {"hit": None, "answered": result["found"], "grounded": not result["found"],
                "top_score": rag.search(row["question"], k=1)[0]["score"]}
    cited = [s["doc_id"] for s in result["sources"]]
    keywords = [k.lower() for k in str(row["answer_keyword"]).split("|")]
    has_fact = any(k in result["text"].lower() for k in keywords)
    return {"hit": any(d in expected for d in top3), "answered": result["found"],
            "grounded": result["found"] and any(d in expected for d in cited) and has_fact,
            "top_score": rag.search(row["question"], k=1)[0]["score"]}


if __name__ == "__main__":
    questions = pd.read_csv(os.path.join(HERE, "eval", "questions.csv")).fillna("")
    graded = pd.concat([questions, questions.apply(grade, axis=1, result_type="expand")], axis=1)

    rows = []
    for module, part in list(graded.groupby("module", sort=False)) + [("ALL", graded)]:
        ans = part[part["module"] != "off-topic"]
        off = part[part["module"] == "off-topic"]
        rows.append({"module": module, "questions": len(part),
                     "Hit@3": round(ans["hit"].mean(), 2) if len(ans) else "-",
                     "Answered": round(ans["answered"].mean(), 2) if len(ans) else "-",
                     "Off-topic refused": f"{(~off['answered'].astype(bool)).sum()}/{len(off)}" if len(off) else "-",
                     "Grounded": round(part["grounded"].mean(), 2)})
    table = pd.DataFrame(rows)

    # Threshold sweep: answered (answerable) vs refused (off-topic) for different thresholds
    answerable = graded[graded["module"] != "off-topic"]["top_score"]
    off_topic = graded[graded["module"] == "off-topic"]["top_score"]
    sweep = pd.DataFrame([{"threshold": t,
                           "answered (answerable)": round((answerable >= t).mean(), 2),
                           "refused (off-topic)": f"{(off_topic < t).sum()}/{len(off_topic)}"}
                          for t in [0.40, 0.42, 0.44, 0.46, 0.47, 0.48, 0.50, 0.52, 0.55]])

    misses = graded[(graded["module"] != "off-topic") & (~graded["grounded"].astype(bool))]
    report = ["# Ask AgriBot - evaluation on the combined corpus", "",
              f"Corpus: {len({c['doc_id'] for c in rag.CHUNKS})} notes, {len(rag.CHUNKS)} chunks. "
              f"Threshold = {rag.THRESHOLD}. No LLM (free extractive mode).", "",
              md_table(table), "",
              "## Threshold sweep (top hybrid score of each question)", "",
              f"Highest off-topic score: {off_topic.max():.3f}. Lowest answerable score: {answerable.min():.3f}. "
              f"Answerable questions below the highest off-topic score: {(answerable <= off_topic.max()).sum()}.", "",
              md_table(sweep), "",
              f"## Answerable questions not grounded ({len(misses)})", "",
              md_table(misses[["module", "question", "expected_doc_ids", "answer_keyword", "hit", "answered"]])]
    open(os.path.join(HERE, "eval", "results.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    print("\n".join(report))
