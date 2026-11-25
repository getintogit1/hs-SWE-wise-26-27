import os, re
import rdflib
from dotenv import load_dotenv
from openai import OpenAI
from helfer import lade_fragen, entferne_service, gleiches_ergebnis

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"]
)

# --- 1. Prompt bauen: wörtlich aus Sequeda et al., Abb. 3 ---
ontologie = open("cwd-benchmark-data/ACME_Insurance/ontology/insurance.ttl").read()
frage = next(f for f in lade_fragen() if f["frage"] == "How many claims do we have?")

prompt = f"""Given the OWL model described in the following TTL file:
{ontologie}
Write a SPARQL query that answers the question. The data for your query is available in a SERVICE identified by <mapped>. Do not explain the query. return just the query, so it can be run verbatim from your response.
Here's the question:
"{frage["frage"]}\""""

# --- 2. Modell fragen: identisch zur SQL-Bedingung ---
response = client.chat.completions.create(
    model="openai/gpt-4",
    messages=[{"role": "user", "content": prompt}],
    max_tokens=2048,
    temperature=0.3,
    n=1,
)
antwort = response.choices[0].message.content
print("ANTWORT DES MODELLS:\n", antwort)
print(
    "Tokens:",
    response.usage.prompt_tokens,
    "+",
    response.usage.completion_tokens,
    "| Kosten:",
    response.usage.cost,
    "$",
)

# --- 3. Abfrage herauslösen ---
m = re.search(r"```(?:sparql)?\s*(.*?)```", antwort, re.S | re.I)
sparql = (m.group(1) if m else antwort).strip()

# --- 4. Auf dem Graphen ausführen und mit Gold vergleichen ---
kg = rdflib.Graph().parse("acme.nt", format="nt")
lauf = lambda q: [
    tuple(None if v is None else v.toPython() for v in r)
    for r in kg.query(entferne_service(q))
]
ergebnis = lauf(sparql)
gold = lauf(frage["sparql"][0])
print(
    "Modell:",
    ergebnis,
    "| Gold:",
    gold,
    "| korrekt:",
    gleiches_ergebnis(ergebnis, gold),
)
