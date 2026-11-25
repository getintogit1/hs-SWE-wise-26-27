import sqlite3, rdflib
from helfer import (
    lade_fragen,
    fix_kommentare,
    date_diff,
    entferne_service,
    gleiches_ergebnis,
)

con = sqlite3.connect("acme.db")
con.create_function("DATE_DIFF", 3, date_diff)
kg = rdflib.Graph().parse("acme.nt", format="nt")

fragen = lade_fragen()

from collections import Counter
from helfer import lade_fragen

print(Counter(f["quadrant"] for f in lade_fragen()))

ok = 0
for f in fragen:
    try:
        erg_sql = con.execute(fix_kommentare(f["sql"][0])).fetchall()
        erg_sparql = [
            tuple(None if v is None else v.toPython() for v in r)
            for r in kg.query(entferne_service(f["sparql"][0]))
        ]
        gleich = gleiches_ergebnis(erg_sql, erg_sparql)
        notiz = "" if gleich else f"SQL {erg_sql[:2]} | SPARQL {erg_sparql[:2]}"
    except Exception as e:
        gleich, notiz = False, f"FEHLER: {e}"
    ok += gleich
    print(f"{'OK ' if gleich else 'ABW'} {f['quadrant']} {f['frage'][:55]:55} {notiz}")

print(f"\n{ok}/{len(fragen)} Fragen: Gold-SQL und Gold-SPARQL liefern dasselbe")
