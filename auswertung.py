import json
from collections import defaultdict
from statistics import mean

QUADRANTEN = ["LQLS", "HQLS", "LQHS", "HQHS"]
runs = [json.loads(z) for z in open("results/runs.jsonl")]

# EA je Lauf -> OEA je Frage (Anteil korrekter Läufe)
ea = defaultdict(list)  # (modell, sprache, frage) -> [True, False, ...]
quadrant = {}
for r in runs:
    ea[(r["model"], r["sprache"], r["frage"])].append(r["korrekt"])
    quadrant[r["frage"]] = r["quadrant"]

for modell, sprache in sorted({(m, s) for m, s, _ in ea}):
    oea = {f: mean(v) for (m, s, f), v in ea.items() if (m, s) == (modell, sprache)}
    laeufe = max(len(v) for (m, s, _), v in ea.items() if (m, s) == (modell, sprache))
    teil = [r for r in runs if r["model"] == modell and r["sprache"] == sprache]

    # AOEA gesamt und je Quadrant
    aoea = 100 * mean(oea.values())
    je_q = {
        q: 100 * mean([v for f, v in oea.items() if quadrant[f] == q])
        for q in QUADRANTEN
    }

    # Effizienz
    kosten = sum(r.get("kosten") or 0 for r in teil)
    korrekt = sum(r["korrekt"] for r in teil)
    tokens = mean(
        r["prompt_tokens"] + r["antwort_tokens"] for r in teil if "prompt_tokens" in r
    )

    print(f"\n{modell} | {sprache} | {len(oea)} Fragen × {laeufe} Lauf/Läufe")
    print(f"  AOEA gesamt: {aoea:.1f} %")
    print("  je Quadrant: " + "  ".join(f"{q} {v:.1f} %" for q, v in je_q.items()))
    print(
        f"  Tokens/Anfrage: {tokens:.0f} | Kosten gesamt: {kosten:.2f} $ | Kosten/korrekte Antwort: {kosten / max(korrekt, 1):.3f} $"
    )

print("\nOriginal (GPT-4, 2023): SQL 16,7 % | KG 54,2 %")
