"""Prüft, ob die eigenen Anpassungen (gegenüber dem Original) die Ergebnisse verzerren.
Nutzt nur das Log, keine neuen Modellaufrufe.  Aufruf: python3 pruefe_eingriffe.py
"""

import itertools, json, re, sqlite3
from collections import Counter

import rdflib
from helfer import (
    lade_fragen,
    fix_kommentare,
    date_diff,
    entferne_service,
    gleiches_ergebnis,
    normalisiere,
)

runs = [json.loads(z) for z in open("results/runs.jsonl")]
fragen = {f["frage"]: f for f in lade_fragen()}

con = sqlite3.connect("acme.db")
con.create_function("DATE_DIFF", 3, date_diff)
kg = rdflib.Graph().parse("acme.nt", format="nt")


def ausfuehren(sprache, q):
    if sprache == "sql":
        return con.execute(fix_kommentare(q)).fetchall()
    return [
        tuple(None if v is None else v.toPython() for v in r)
        for r in kg.query(entferne_service(q))
    ]


# ---------------------------------------------------------------- strenger Vergleich (Spider-artig)
def streng_gleich(a, b):
    """Spalten dürfen nur als GANZE vertauscht werden; Werte bleiben in ihrer Spalte."""
    if len(a) != len(b):
        return False
    if not a:
        return True
    n = len(a[0])
    if n != len(b[0]):
        return False
    norm = lambda rows: sorted(
        (tuple(normalisiere(v) for v in r) for r in rows), key=str
    )
    zb = norm(b)
    if n > 7:  # zu viele Permutationen -> nur gleiche Reihenfolge
        return norm(a) == zb
    return any(
        norm([tuple(r[i] for i in perm) for r in a]) == zb
        for perm in itertools.permutations(range(n))
    )


# ---------------------------------------------------------------- Tabellen außerhalb des DDL
ddl = open("cwd-benchmark-data/ACME_Insurance/DDL/ACME_small.ddl").read()
ddl_tab = {t.lower() for t in re.findall(r"CREATE TABLE\s+(\w+)", ddl)}
alle_tab = {
    r[0].lower()
    for r in con.execute("select name from sqlite_master where type='table'")
}
extra_tab = alle_tab - ddl_tab

print("=" * 70)
print("1) SQL-Abfragen, die Tabellen AUSSERHALB des DDL nutzen")
print("   (laufen nur, weil deine DB zusätzliche CSV-Tabellen enthält)")
treffer = 0
for r in runs:
    if r["sprache"] != "sql" or not r.get("abfrage"):
        continue
    genutzt = {t for t in extra_tab if re.search(rf"\b{t}\b", r["abfrage"], re.I)}
    if genutzt:
        treffer += 1
        print(
            f"   {'✓' if r['korrekt'] else '✗'} {r['model']} L{r['lauf']} {r['frage'][:50]} -> {sorted(genutzt)}"
        )
print(f"   Summe: {treffer} Abfragen" + ("  -> kein Einfluss" if treffer == 0 else ""))

print("=" * 70)
print(
    "2) Strenger Vergleich: als korrekt gewertet, aber nur dank großzügigem Vergleich"
)
abweichend = Counter()
for r in runs:
    if not r["korrekt"]:
        continue
    gold = ausfuehren(r["sprache"], fragen[r["frage"]][r["sprache"]][0])
    erg = ausfuehren(r["sprache"], r["abfrage"])
    if not streng_gleich(erg, gold):
        abweichend[(r["model"], r["sprache"])] += 1
        print(f"   {r['model']} {r['sprache']} L{r['lauf']} {r['frage'][:50]}")
        print(f"      Modell: {erg[:2]}  |  Gold: {gold[:2]}")
for (m, s), n in abweichend.items():
    print(f"   -> {m} {s}: {n} Läufe wären streng bewertet falsch")
if not abweichend:
    print("   keine -> der großzügigere Vergleich hat kein Ergebnis verändert")

print("=" * 70)
print("3) Weitere Eingriffe, die das Modell betreffen")
for s in ("sql", "sparql"):
    teil = [r for r in runs if r["sprache"] == s and "antwort" in r]
    block = sum("```" in r["antwort"] for r in teil)
    print(
        f"   {s}: Codeblock entfernt bei {block}/{len(teil)} Antworten (betrifft beide Bedingungen)"
    )
dd = [
    r
    for r in runs
    if r["sprache"] == "sql"
    and re.search(r"\bDATE_DIFF\s*\(", r.get("abfrage") or "", re.I)
]
print(
    f"   sql: Abfragen mit nachgebildetem DATE_DIFF: {len(dd)} (davon korrekt: {sum(r['korrekt'] for r in dd)})"
)
