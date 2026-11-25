"""Schritt 8: Stellt alle Benchmark-Fragen an ein Modell und schreibt jeden Lauf ins Log.

Aufruf:
  python3 run_benchmark.py --model openai/gpt-4 --runs 1 --limit 3   # Test: 3 Fragen
  python3 run_benchmark.py --model openai/gpt-4 --runs 1             # 1 kompletter Durchlauf
  python3 run_benchmark.py --model openai/gpt-4 --runs 3             # ergänzt Lauf 2 und 3
  python3 run_benchmark.py --model openai/gpt-6.1-sol --reasoning low --runs 3
  python3 run_benchmark.py --model deepseek/deepseek-v4.1-flash --provider novita --quant fp8 --runs 3

Bereits erledigte Läufe stehen im Log und werden übersprungen (Abbruch und Neustart jederzeit möglich).
"""

import argparse, json, os, re, sqlite3, time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as ZeitUeberschreitung
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import rdflib
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

from helfer import (
    lade_fragen,
    fix_kommentare,
    date_diff,
    entferne_service,
    gleiches_ergebnis,
)

# ------------------------------------------------------------------ 1. Einstellungen
p = argparse.ArgumentParser()
p.add_argument("--model", required=True)  # z. B. openai/gpt-4
p.add_argument("--runs", type=int, default=1)  # Anzahl Läufe je Frage
p.add_argument("--langs", nargs="+", default=["sql", "sparql"])
p.add_argument(
    "--limit", type=int, default=None
)  # nur die ersten N Fragen (zum Testen)
p.add_argument(
    "--reasoning", default=None
)  # z. B. minimal / low; leer = Modellstandard
p.add_argument(
    "--provider", default=None
)  # fester Anbieter bei OpenRouter, z. B. novita; leer = OpenRouter wählt
p.add_argument(
    "--quant", default=None
)  # gewünschte Quantisierung, z. B. fp8; nur zusammen mit --provider sinnvoll
args = p.parse_args()

MAX_TOKENS, TEMPERATURE, TIMEOUT_S = 2048, 0.3, 60  # wie im Original (Abschnitt 4.2)
LOG = Path("results/runs.jsonl")
# Code-Stand, mit dem jeder Lauf entsteht (steht in jedem Log-Eintrag)
CODE_VERSION = subprocess.run(
    ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True
).stdout.strip()
LOG.parent.mkdir(exist_ok=True)

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"]
)

# ------------------------------------------------------------------ 2. Daten laden
ddl = open("cwd-benchmark-data/ACME_Insurance/DDL/ACME_small.ddl").read()
ontologie = open("cwd-benchmark-data/ACME_Insurance/ontology/insurance.ttl").read()
fragen = sorted(lade_fragen(), key=lambda f: f["frage"])  # feste Reihenfolge
if args.limit:
    fragen = fragen[: args.limit]

con = sqlite3.connect("acme.db", check_same_thread=False)
con.create_function("DATE_DIFF", 3, date_diff)
kg = rdflib.Graph().parse("acme.nt", format="nt")

# ------------------------------------------------------------------ 3. Bausteine (aus Schritt 6)


def zusatz_parameter():
    # OpenRouter-spezifische Angaben: Reasoning-Stufe und fester Anbieter (ohne Ausweichen)
    zusatz = {}
    if args.reasoning == "off":
        zusatz["reasoning"] = {"enabled": False}  # Denkmodus ganz aus
    elif args.reasoning:
        zusatz["reasoning"] = {"effort": args.reasoning}
    if args.provider:
        zusatz["provider"] = {"order": [args.provider], "allow_fallbacks": False}
        if args.quant:
            zusatz["provider"]["quantizations"] = [args.quant]
    return zusatz


def frage_modell(prompt):
    # Bei Rate Limit (429) oder Serverfehler (5xx) warten und erneut versuchen.
    # Das ist ein Problem der Verbindung, nicht des Modells -> darf nicht als "falsch" zählen.
    for versuch in range(1, 9):
        try:
            return client.chat.completions.create(
                model=args.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                n=1,
                extra_body=zusatz_parameter(),
            )
        except APIStatusError as e:
            if e.status_code == 429 or e.status_code >= 500:
                warte = 15 * versuch
                print(f"   … {e.status_code}, warte {warte} s (Versuch {versuch}/8)")
                time.sleep(warte)
            else:
                raise
    raise SystemExit(
        "Abbruch: Rate Limit hält an. Später neu starten, das Log bleibt erhalten."
    )


def baue_prompt(sprache, frage):
    if sprache == "sql":
        return f"""Given the database described by the following DDL:
{ddl}
Write a SQL query that answers the following question. Do not explain the query. return just the query, so it can be run verbatim from your response.
Here's the question:
"{frage}\""""
    return f"""Given the OWL model described in the following TTL file:
{ontologie}
Write a SPARQL query that answers the question. The data for your query is available in a SERVICE identified by <mapped>. Do not explain the query. return just the query, so it can be run verbatim from your response.
Here's the question:
"{frage}\""""


def herausloesen(antwort):
    m = re.search(r"```(?:sql|sparql)?\s*(.*?)```", antwort, re.S | re.I)
    return (m.group(1) if m else antwort).strip()


def ausfuehren(sprache, abfrage):
    if sprache == "sql":
        return con.execute(fix_kommentare(abfrage)).fetchall()
    return [
        tuple(None if v is None else v.toPython() for v in r)
        for r in kg.query(entferne_service(abfrage))
    ]


pool = ThreadPoolExecutor(max_workers=1)


def ausfuehren_mit_timeout(sprache, abfrage):
    # Abfragen, die länger als 60 s laufen, gelten als Fehlschlag (Original 4.2)
    if sprache == "sql":
        ende = time.time() + TIMEOUT_S
        con.set_progress_handler(
            lambda: int(time.time() > ende), 10_000
        )  # SQLite bricht dann ab
        try:
            return ausfuehren(sprache, abfrage)
        finally:
            con.set_progress_handler(None, 0)
    return pool.submit(ausfuehren, sprache, abfrage).result(timeout=TIMEOUT_S)


# ------------------------------------------------------------------ 4. Was steht schon im Log?
erledigt = set()
if LOG.exists():
    for zeile in LOG.read_text().splitlines():
        r = json.loads(zeile)
        erledigt.add((r["model"], r["sprache"], r["frage"], r["lauf"]))

# ------------------------------------------------------------------ 5. Die Schleife
for lauf in range(1, args.runs + 1):
    for sprache in args.langs:
        for f in fragen:
            if (args.model, sprache, f["frage"], lauf) in erledigt:
                continue

            eintrag = {
                "zeit": datetime.now(timezone.utc).isoformat(),
                "model": args.model,
                "sprache": sprache,
                "lauf": lauf,
                "quadrant": f["quadrant"],
                "frage": f["frage"],
                "reasoning": args.reasoning,
                "provider_gewaehlt": args.provider,
                "quantisierung": args.quant,
                "code_version": CODE_VERSION,
            }
            t0 = time.time()
            try:
                # 5a. Modell fragen
                r = frage_modell(baue_prompt(sprache, f["frage"]))
                eintrag.update(
                    model_gemeldet=r.model,
                    prompt_tokens=r.usage.prompt_tokens,
                    antwort_tokens=r.usage.completion_tokens,
                    kosten=getattr(r.usage, "cost", None),
                    latenz_s=round(time.time() - t0, 2),
                    antwort=r.choices[0].message.content or "",
                    abbruchgrund=r.choices[0].finish_reason,  # "length" = abgeschnitten
                    denk_tokens=getattr(
                        getattr(r.usage, "completion_tokens_details", None),
                        "reasoning_tokens",
                        None,
                    ),
                    anbieter=getattr(
                        r, "provider", None
                    ),  # welcher Anbieter bei OpenRouter geantwortet hat
                )
                # 5b. Abfrage herauslösen, ausführen, vergleichen
                eintrag["abfrage"] = herausloesen(eintrag["antwort"])
                ergebnis = ausfuehren_mit_timeout(sprache, eintrag["abfrage"])
                gold = ausfuehren(sprache, f[sprache][0])
                eintrag["korrekt"] = gleiches_ergebnis(ergebnis, gold)
                eintrag["ergebnis"] = str(ergebnis[:5])

            except APIStatusError as e:
                if (
                    e.status_code
                    in (
                        400,
                        401,
                        402,
                        403,
                        404,
                    )
                ):  # 400 Parameter passt nicht zum Modell; 401-403 Key/Guthaben -> sofort stoppen, nicht werten
                    raise SystemExit(
                        f"Abbruch, API meldet {e.status_code}: {e.message}"
                    )
                eintrag.update(
                    korrekt=False, fehler=f"API {e.status_code}: {e.message}"[:300]
                )
            except ZeitUeberschreitung:
                eintrag.update(korrekt=False, fehler="Timeout (> 60 s)")
            except (
                Exception
            ) as e:  # jeder andere Fehler zählt als falsch (Original 4.3)
                eintrag.update(korrekt=False, fehler=f"{type(e).__name__}: {e}"[:300])

            with LOG.open("a") as log:  # sofort schreiben -> nichts geht verloren
                log.write(json.dumps(eintrag, ensure_ascii=False, default=str) + "\n")
            print(
                f"Lauf {lauf} {sprache:6} {f['quadrant']} {'✓' if eintrag['korrekt'] else '✗'} "
                f"{f['frage'][:55]:55} {eintrag.get('fehler', '')[:40]}"
            )
            time.sleep(2)

pool.shutdown(wait=False)
