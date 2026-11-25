import json
from collections import defaultdict
from statistics import mean
from scipy.stats import wilcoxon

runs = [json.loads(z) for z in open("results/runs.jsonl")]
ea = defaultdict(list)
for r in runs:
    ea[(r["model"], r["sprache"], r["frage"])].append(r["korrekt"])

for modell in sorted({m for m, _, _ in ea}):
    fragen = sorted({f for m, _, f in ea if m == modell})
    sql = [mean(ea[(modell, "sql", f)]) for f in fragen]       # OEA je Frage
    kg  = [mean(ea[(modell, "sparql", f)]) for f in fragen]
    stat, p = wilcoxon(kg, sql)                                  # gepaart, zweiseitig
    besser, schlechter = sum(k > s for k, s in zip(kg, sql)), sum(k < s for k, s in zip(kg, sql))
    print(f"{modell}: KG besser bei {besser}, schlechter bei {schlechter}, gleich bei {len(fragen)-besser-schlechter} Fragen | Wilcoxon p = {p:.4f}")
