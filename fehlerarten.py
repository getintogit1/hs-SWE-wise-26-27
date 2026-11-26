"""Zählt die Fehlerarten je Modell und Bedingung aus dem Log (keine neuen Modellaufrufe).
Aufruf: python3 fehlerarten.py
"""
import json, re
from collections import Counter, defaultdict

DIALEKT = re.compile(r"no such function|near \"(ISNULL|DATEDIFF|TOP|LIMIT)\"|no such column: (DAY|MONTH|YEAR)\b", re.I)

def art(r):
    if r["korrekt"]:
        return "korrekt"
    f = r.get("fehler", "")
    if not f:
        return "falsches Ergebnis"                  # Abfrage lief, Ergebnis weicht ab
    if f.startswith("Timeout"):
        return "Timeout"
    if DIALEKT.search(f):
        return "Dialekt (Funktion fehlt)"
    if "no such column" in f or "no such table" in f:
        return "erfundene Spalte/Tabelle"
    if "ambiguous column" in f:
        return "mehrdeutige Spalte"
    if "syntax error" in f or "Expected" in f or "ParseException" in f:
        return "Syntaxfehler"
    return "sonstiger Fehler"

runs = [json.loads(z) for z in open("results/runs.jsonl")]
tab = defaultdict(Counter)
for r in runs:
    tab[(r["model"], r["sprache"])][art(r)] += 1

arten = ["korrekt", "falsches Ergebnis", "erfundene Spalte/Tabelle", "Dialekt (Funktion fehlt)",
         "Syntaxfehler", "mehrdeutige Spalte", "Timeout", "sonstiger Fehler"]
for (m, s), c in sorted(tab.items()):
    gesamt = sum(c.values())
    print(f"\n{m} | {s} | {gesamt} Läufe")
    for a in arten:
        if c[a]:
            print(f"   {a:28} {c[a]:4}  ({100 * c[a] / gesamt:4.1f} %)")

print("\nBeispiele für 'sonstiger Fehler' (zum Nachschärfen der Kategorien):")
for r in runs:
    if not r["korrekt"] and art(r) == "sonstiger Fehler":
        print("  ", r["model"], r["sprache"], "|", r.get("fehler", "")[:100])
