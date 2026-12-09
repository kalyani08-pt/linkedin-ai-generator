"""Reproducible local checks and optional paired Gemini prompt experiment."""
import argparse
import json
import statistics
from pathlib import Path
from time import perf_counter
from content_analyzer import analyze_content, validate_content
from prompt_builder import build_prompt

CASES = [
    {"topic":"Completed a nine-month data analytics internship.", "category":"Internship", "length":"Short", "hashtag_count":2, "emojis":"None"},
    {"topic":"Built a Python application that tracks saved drafts.", "category":"Project showcase", "length":"Medium", "hashtag_count":3, "emojis":"None"},
    {"topic":"Explain why data validation matters.", "category":"Educational", "length":"Short", "hashtag_count":0, "emojis":"None"},
]

def evaluate_output(text, preferences):
    start = perf_counter()
    metrics = analyze_content(text)
    checks = validate_content(metrics, preferences["length"], preferences["hashtag_count"], preferences["emojis"])
    return {"words":metrics["words"], "checks":checks, "passed":all(checks.values()),
            "compliance":sum(checks.values())/len(checks), "analysis_seconds":round(perf_counter()-start,6)}

def run_evaluation(live=False, repeats=1):
    rows = []
    if live:
        from backend import request_text, GenerationError
        import os
        model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    else:
        model = None
    for case in CASES:
        prefs = {k:v for k,v in case.items() if k != "topic"}
        for trial in range(repeats):
            if not live:
                # Synthetic fixture only; this is not an AI performance result.
                sample = "Data quality improves decisions. " * 15 + " ".join("#Topic"+str(i) for i in range(case["hashtag_count"]))
                rows.append({"topic":case["topic"],"mode":"fixture","trial":trial+1,**evaluate_output(sample,prefs)})
                continue
            basic = f"Write a LinkedIn post about {case['topic']} in a professional tone. Target length: {prefs['length']}. Include {prefs['hashtag_count']} hashtags and no emojis."
            advanced = build_prompt(case["topic"], "Authoritative & Professional", "General Business", **prefs)
            # Alternate order to reduce systematic request-order bias.
            pair = [("basic",basic),("advanced",advanced)]
            if trial % 2:
                pair.reverse()
            for mode,prompt in pair:
                start = perf_counter()
                try:
                    text = request_text(prompt)
                    elapsed = perf_counter()-start
                    rows.append({"topic":case["topic"],"mode":mode,"trial":trial+1,
                                 "generation_seconds":round(elapsed,3),"output":text,**evaluate_output(text,prefs)})
                except GenerationError as exc:
                    rows.append({"topic":case["topic"],"mode":mode,"trial":trial+1,"error":str(exc)})
    summary = {}
    for mode in sorted({r["mode"] for r in rows}):
        group = [r for r in rows if r["mode"]==mode]
        valid = [r for r in group if "compliance" in r]
        times = [r["generation_seconds"] for r in valid if "generation_seconds" in r]
        summary[mode] = {"attempts":len(group),"successful":len(valid),"all_checks_passed":sum(r["passed"] for r in valid),
                         "mean_compliance":statistics.mean(r["compliance"] for r in valid) if valid else None,
                         "mean_analysis_seconds":statistics.mean(r["analysis_seconds"] for r in valid) if valid else None,
                         "median_generation_seconds":statistics.median(times) if times else None}
    return {"mode":"live" if live else "synthetic fixtures", "model":model, "summary":summary, "results":rows,
            "limitations":"Small exploratory sample; compliance is not factual accuracy, engagement, or general model quality. Failed requests excluded from compliance averages and counted separately."}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live",action="store_true",help="Make paid/quota-consuming Gemini requests.")
    parser.add_argument("--repeats",type=int,default=1)
    parser.add_argument("--output",default="evaluation_report.json")
    args=parser.parse_args()
    if not 1 <= args.repeats <= 10:
        parser.error("repeats must be between 1 and 10")
    report=run_evaluation(args.live,args.repeats)
    Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(report["summary"],indent=2))
