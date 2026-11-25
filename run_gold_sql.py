import sqlite3
import rdflib

from datetime import date
from helfer import fix_kommentare, date_diff

bench = rdflib.Graph().parse(
    "cwd-benchmark-data/ACME_Insurance/investigation/acme-benchmark.ttl"
)

rows = bench.query("""
PREFIX QandA: <http://models.data.world/benchmarks/QandA#>
PREFIX dct:   <http://purl.org/dc/terms/>
SELECT ?frage ?quadrant ?sql WHERE {
    ?q QandA:inLanguage QandA:SQL ;
       QandA:queryText  ?sql ;
       dct:description  ?frage ;
       dct:title        ?quadrant .
}
""")

gold = [(str(f), str(t).split(":")[0], str(s)) for f, t, s in rows]
print(len(gold), "Gold-SQL-Abfragen gefunden")


con = sqlite3.connect("acme.db")


con.create_function("DATE_DIFF", 3, date_diff)
ok = 0
for frage, quadrant, sql in gold:
    try:
        sql = fix_kommentare(sql)
        ergebnis = con.execute(sql).fetchall()
        ok += 1
        print(f"OK  {quadrant} {frage[:60]:60} -> {ergebnis[:2]}")
    except Exception as e:
        print(f"ERR {quadrant} {frage[:60]:60} -> {e}")

print(f"\n{ok}/{len(gold)} laufen ohne Fehler")
