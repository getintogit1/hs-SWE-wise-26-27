# helfer.py
import re
from datetime import date
import rdflib
from decimal import Decimal
from rdflib.plugins.sparql.operators import register_custom_function


def fix_kommentare(sql):
    # MySQL-Kommentar "#" -> Standard-SQL-Kommentar "--"
    return "\n".join(
        zeile.replace("#", "--", 1) if zeile.strip().startswith("#") else zeile
        for zeile in sql.splitlines()
    )


def date_diff(start, ende, einheit):
    if start is None or ende is None:
        return None
    return (date.fromisoformat(ende[:10]) - date.fromisoformat(start[:10])).days


Q = rdflib.Namespace("http://models.data.world/benchmarks/QandA#")
DCT = rdflib.Namespace("http://purl.org/dc/terms/")


# ergibt 44 Fragen. Jede hat eine Liste von Gold-SQL-Abfragen (bei einer Frage sind es zwei) und eine Gold-SPARQL.
def lade_fragen(
    pfad="cwd-benchmark-data/ACME_Insurance/investigation/acme-benchmark.ttl",
):
    g = rdflib.Graph().parse(pfad)
    fragen = []
    for inq in g.subjects(rdflib.RDF.type, Q.Inquiry):
        f = {
            "frage": sorted(str(p).strip() for p in g.objects(inq, Q.prompt))[0],
            "sql": [],
            "sparql": [],
        }
        for abfrage in g.objects(inq, Q.expects):
            sprache = (
                str(g.value(abfrage, Q.inLanguage)).split("#")[-1].lower()
            )  # "sql" / "sparql"
            f[sprache].append(str(g.value(abfrage, Q.queryText)))
            f["quadrant"] = str(g.value(abfrage, DCT.title)).split(":")[0]
        fragen.append(f)
    return fragen


def entferne_service(sparql):
    # "SERVICE xyz { INHALT }"  ->  "INHALT"
    while m := re.search(r"SERVICE\s+(<[^>]*>|[\w\-]*:[\w\-]*)\s*\{", sparql, re.I):
        tiefe, i = 1, m.end()
        while tiefe and i < len(sparql):  # passende schließende Klammer suchen
            tiefe += {"{": 1, "}": -1}.get(sparql[i], 0)
            i += 1
        sparql = sparql[: m.start()] + sparql[m.end() : i - 1] + sparql[i:]
    return sparql


def _sparql_date_diff(start, ende, einheit=None):
    d = lambda x: date.fromisoformat(str(x)[:10])
    return rdflib.Literal((d(ende) - d(start)).days)


register_custom_function(
    rdflib.URIRef("http://data.world/function/functions#date_diff"), _sparql_date_diff
)


def normalisiere(wert):
    if isinstance(wert, (int, float, Decimal)):
        return round(float(wert), 2)
    if isinstance(wert, str):
        try:
            return round(float(wert), 2)  # "12312701" und 12312701 sollen gleich sein
        except ValueError:
            return wert.strip()
    return None if wert is None else str(wert)


def gleiches_ergebnis(a, b):
    # jede Zeile: Werte sortieren (Spaltenreihenfolge egal); dann Zeilen sortieren (Zeilenreihenfolge egal)
    zeile = lambda r: tuple(sorted((normalisiere(v) for v in r), key=str))
    return sorted(map(zeile, a), key=str) == sorted(map(zeile, b), key=str)


if __name__ == "__main__":
    gold = [
        ("12312701", "2019-01-15", "2019-01-31"),
        ("12312702", "2019-06-02", "2019-06-27"),
    ]
    richtig = [
        ("12312702", "2019-06-27", "2019-06-02"),
        ("12312701", "2019-01-31", "2019-01-15"),
    ]
    falsch = [(1, "2019-01-31", "2019-01-15"), (2, "2019-06-27", "2019-06-02")]
    print(
        gleiches_ergebnis(gold, richtig), gleiches_ergebnis(gold, falsch)
    )  # True False
