import re, sqlite3
from pathlib import Path
import rdflib

SRC = Path(
    "cwd-benchmark-data/ACME_Insurance/data/data.world_P&C_Insurance_Ontology_V1.r2rml"
)
text = SRC.read_text()

# Anpassung A: Tabellennamen von data.world -> SQLite
text = text.replace("myinsurancecompany.omg-pc-database.", "")

# Anpassung B: Fehler im veröffentlichten Mapping
text = text.replace(
    "/PolicyHolder-{party_identifier}", "/Policy-Holder-{party_identifier}"
)

mapping = rdflib.Graph().parse(data=text, format="turtle")
print(len(mapping), "Tripel im Mapping")

RR = rdflib.Namespace("http://www.w3.org/ns/r2rml#")
con = sqlite3.connect("acme.db")
kg = rdflib.Graph()


def fuelle_template(template, zeile):
    # ".../Claim-{claim_identifier}" + Zeile -> ".../Claim-1"
    def ersetze(m):
        wert = zeile.get(m.group(1).lower())
        if wert is None:
            raise KeyError  # fehlender Wert -> kein Knoten (R2RML-Regel)
        return str(wert)

    return re.sub(r"\{([^}]+)\}", ersetze, str(template))


def baue_term(map_knoten, zeile):
    # subjectMap oder objectMap -> Knoten (template) oder Wert (column)
    try:
        if (t := mapping.value(map_knoten, RR.template)) is not None:
            return rdflib.URIRef(fuelle_template(t, zeile))
        if (c := mapping.value(map_knoten, RR.column)) is not None:
            wert = zeile.get(str(c).lower())
            return None if wert is None else rdflib.Literal(wert)
    except KeyError:
        return None


for tm in mapping.subjects(rdflib.RDF.type, RR.TriplesMap):
    # 1) logicalTable: woher kommen die Zeilen?
    lt = mapping.value(tm, RR.logicalTable)
    sql = (
        mapping.value(lt, RR.sqlQuery)
        or f"SELECT * FROM {mapping.value(lt, RR.tableName)}"
    )
    cur = con.execute(str(sql))
    spalten = [d[0].lower() for d in cur.description]

    sm = mapping.value(tm, RR.subjectMap)
    for werte in cur.fetchall():
        zeile = dict(zip(spalten, werte))
        # 2) subjectMap: Knoten bauen
        s = baue_term(sm, zeile)
        if s is None:
            continue
        for klasse in mapping.objects(sm, RR["class"]):
            kg.add((s, rdflib.RDF.type, klasse))
        # 3) predicateObjectMap: Kanten bauen
        for pom in mapping.objects(tm, RR.predicateObjectMap):
            o = baue_term(mapping.value(pom, RR.objectMap), zeile)
            if o is not None:
                kg.add((s, mapping.value(pom, RR.predicate), o))

kg.serialize("acme.nt", format="nt")
print(len(kg), "Tripel im Knowledge Graph -> acme.nt")


r = kg.query("""
PREFIX in: <http://data.world/schema/insurance/>
SELECT (COUNT(?c) AS ?anzahl) WHERE { ?c a in:Claim }
""")
print("Schäden im Graph:", list(r))
