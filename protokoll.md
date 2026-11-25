# Replikationsprotokoll – Sequeda et al. (GRADES-NDA '24)

## Umgebung

| | Wert |
|---|---|
| Benchmark-Commit | `0b75eb62eaf7ea315a863cd7611ebc908149f7e0` |
| Stand des Commits | Tue Nov 14 11:05:04 2023 -0600 |
| Python | 3.10.12 |
| SQLite / rdflib | 3.37.2 / 7.6.0 |
| Betriebssystem | Linux 5.15.0-171-generic, x86_64, glibc 2.35 |
| Hardware | Intel Core i5-6300U @ 2,40 GHz · 15 GiB RAM · keine dedizierte GPU |
| Modellzugang | OpenRouter (OpenAI-kompatible API, `https://openrouter.ai/api/v1`) |
| Eigenes Repository | `github.com/getintogit1/hs-SWE-wise-26-27` |

## Benchmark-Umfang

| Quadrant | Fragen |
|---|---|
| LQLS (Low Question / Low Schema) | 13 |
| HQLS (High Question / Low Schema) | 11 |
| LQHS (Low Question / High Schema) | 10 |
| HQHS (High Question / High Schema) | 10 |
| **Gesamt** | **44** |

## Modelle

| Rolle | Modell | Status |
|---|---|---|
| Anker (Reproduktion) | `openai/gpt-4` über OpenRouter | festgelegt |
| Frontier | `…` | offen (Rücksprache Prof: OpenAI oder anderer Anbieter?) |
| Offenes Modell | `…` | offen (über OpenRouter, da lokal keine GPU) |

### Modellverfügbarkeit (Stand 25.11.2026)
- OpenAI-API direkt: `gpt-4`, `gpt-4-0613`, `gpt-4-turbo` nicht mehr verfügbar; ältestes GPT-4-Textmodell: `gpt-4o-2024-08-06`.
- OpenRouter: „OpenAI: GPT-4“ verfügbar – Kontext 8K, Wissensstand 09/2021, 30 $ / 60 $ pro Mio. Input-/Output-Tokens.
- Zurückgemeldete Version: `openai/gpt-4` (OpenRouter nennt keine Versionsnummer). Nach Kenntnisstand verwies `gpt-4` im Messzeitraum des Originals auf `gpt-4-0613`; ob OpenRouter dieselbe Version nutzt, ist nicht überprüfbar.
- Lokaler Betrieb (Ollama) verworfen: ohne GPU auf dem i5-6300U zu langsam für den SPARQL-Prompt.

## Sessions

### Session 1 – 25.11.2026: Schritte 1–5 (Aufbau ohne Modell)

- Repo geklont, Aufbau gesichtet (DDL, CSV, Ontologie, R2RML, Fragen).
- `build_db.py`: DDL + CSVs → `acme.db` (SQLite).
- `run_gold_sql.py`: alle Gold-SQL-Abfragen ausgeführt → **45/45 fehlerfrei**.
- `build_kg.py`: eigener R2RML-Prozessor, Datenbank + Mapping → `acme.nt` (**228 Tripel**); Kontrolle: 2 Schäden im Graph = 2 Schäden in der Datenbank.
- `helfer.py`: Fragen laden (über Inquiry-Knoten), Dialekt-Anpassungen, Ergebnisvergleich; Vergleich mit Beispiel aus Paper-Anhang 9.1 getestet (richtig/falsch korrekt erkannt).
- `validate.py`: **Gold-SQL und Gold-SPARQL liefern bei 44/44 Fragen dasselbe Ergebnis** → Versuchsumgebung korrekt.
- Analyseplan vor den Modellläufen festgelegt und veröffentlicht: Commit `696c37b` (25.11.2026, 12:03).

### Session 2 – 25.11.2026: Modellwahl und Schritt 6 (Einzelfragen)

- Modellverfügbarkeit geprüft (siehe oben), Anker festgelegt: `openai/gpt-4` über OpenRouter.
- Verbindungstest erfolgreich; OpenRouter liefert je Aufruf die tatsächlichen Kosten (`usage.cost`) → Kosten werden gemessen, nicht geschätzt.
- `benchmark_question.py` / `benchmark_question_kg.py`: Frage „How many claims do we have?“ mit Original-Prompts und -Parametern:

| | SQL | SPARQL (KG) |
|---|---|---|
| Prompt-Tokens | 1.565 | 2.841 (Faktor 1,8) |
| Antwort-Tokens | 15 | 47 |
| Kosten | 0,048 $ | 0,088 $ |
| Ergebnis | `[(2,)]` – korrekt | `[(2,)]` – korrekt |
| Markdown-Codeblock trotz „return just the query“ | ja | ja |
| `SERVICE <mapped>` verwendet | – | ja, wie im Prompt verlangt |

- 8K-Grenze von GPT-4 unkritisch: 2.841 + 2.048 (max_tokens) = 4.889 von 8.192 Tokens.
- Kostenschätzung GPT-4: ca. 6 $ je Durchlauf (88 Aufrufe), ca. 18–20 $ für 3 Durchläufe.


### Erste Fehlerbeobachtung (Testlauf, 25.11.2026)
- Frage "How many claims have been placed by policy number?", GPT-4, SQL: falsch.
  Join Claim–Policy_Coverage_Detail über Insurable_Object_Identifier statt über die Brückentabelle Claim_Coverage
  → Join-Halluzination (Paper 5.4). SPARQL korrekt über in:against / in:hasPolicy.
- Hinweis: Diese Frage gilt als "Low Schema" (≤ 4 Tabellen), braucht aber 4 Tabellen inkl. Brückentabelle.

- Lauf 1 GPT-4 abgeschlossen am 25.11.2026, in 4 Teilen (Rate Limit, zweimal Fehler 402). Durch die Neustart-Funktion fehlt nichts und nichts ist doppelt.
- Fehler 402 trotz Guthaben: OpenRouter reserviert vor jedem Aufruf die maximal möglichen Kosten. Bei knappem Guthaben bricht der Aufruf deshalb ab. Das ist kein Messfehler, weil das Skript stoppt und keinen Eintrag schreibt.

- ### Ergebnis GPT-4 Lauf 1 (vorläufig, 1 Lauf)
| | Gesamt | LQLS | HQLS | LQHS | HQHS | Tokens/Anfrage | Kosten/korrekt |
| SQL | 27,3 | 53,8 | 36,4 | 10,0 | 0,0 | 1.770 | 0,216 $ |
| KG  | 56,8 | 76,9 | 81,8 | 30,0 | 30,0 | 3.026 | 0,169 $ |
- Muster des Originals erhalten (KG in allen Quadranten > SQL; SQL ≈ 0 bei hoher Schemakomplexität).
- SQL +10,6 Pp über Original, v. a. LQLS → prüfen: Zufall (1 Lauf), Strenge des Vergleichs, zufällig korrekte Ergebnisse.
- KG pro Anfrage 1,7× teurer, pro korrekter Antwort günstiger.

## Abweichungen vom Original

| # | Abweichung | Grund | Auswirkung |
|---|---|---|---|
| 1 | SQLite statt Original-Datenbank | Das Paper nennt das System nicht (anonymisiert) | Dialektunterschiede möglich |
| 2 | `NOT NULL` beim Anlegen gelockert | Beispieldaten verletzen die Bedingung | keine, das Modell bekommt das Original-DDL |
| 3 | `decimal` als `REAL` angelegt | SQLite würde sonst ganzzahlig teilen (Loss Ratio 0 statt 0,68) | keine, korrigiert einen Rechenfehler |
| 4 | Doppelte Spaltennamen in CSVs: erstes Vorkommen behalten | Fehler in den Daten | betroffene Dateien: `…` |
| 5 | Weitere CSV-Tabellen ohne DDL geladen | werden für das Mapping (Knowledge Graph) gebraucht | das Modell sieht sie nicht |
| 6 | `#`-Kommentare zu `--` | MySQL/data.world-Dialekt | keine |
| 7 | `DATE_DIFF` als Python-Funktion nachgebildet | data.world-Dialekt | Modelle könnten an dieser Funktion scheitern |
| 8 | Mapping korrigiert: `PolicyHolder-{id}` → `Policy-Holder-{id}` | Inkonsistenz im veröffentlichten R2RML; `hasPolicyHolder` zeigt sonst ins Leere | ohne Korrektur 7 Fragen über den KG unlösbar |
| 9 | Tabellennamen im Mapping gekürzt (`myinsurancecompany.omg-pc-database.` entfernt) | data.world-spezifische Namen | keine |
| 10 | Knowledge Graph lokal materialisiert statt virtualisiert | Original-Virtualisierungssystem nicht genannt; Paper 3.3 erlaubt beides | Latenz nicht mit Original vergleichbar |
| 11 | `SERVICE … { }`-Klammer aus SPARQL entfernt | Daten liegen im lokalen Graph | keine |
| 12 | `fn:date_diff` (SPARQL) nachgebildet | data.world-Dialekt | Modelle könnten an dieser Funktion scheitern |
| 13 | Markdown-Codeblöcke (```` ```sql ```` / ```` ```sparql ````) vor der Ausführung entfernt | GPT-4 setzt sie trotz „return just the query“; Original beschreibt den Umgang nicht | ohne Entfernung wäre jede solche Antwort ein Syntaxfehler |
| 14 | Zeilenumbrüche im Prompt aus dem Layout von Abb. 2/3 abgeleitet | Paper gibt Prompts nur als Abbildung | vermutlich keine |
| 15 | GPT-4 über OpenRouter statt direkt über OpenAI | Original-GPT-4 bei OpenAI nicht mehr verfügbar | genaue Modellversion nicht überprüfbar |

## Befunde

- Im Repo stehen 44 Fragen, im Paper 43.
- **Git-Historie:** Der erste Commit (12.10.2023, während des Messzeitraums 20.09.–13.10.2023) enthält nur eine README. Daten, Fragen und Ontologie wurden am 13.11.2023 in einem Schritt veröffentlicht (`41ae53a`), das R2RML-Mapping kurz danach (`3faadd5`). Spätere Commits ändern nur README und Lizenz. Ein älterer Datenstand existiert also nicht; der verwendete Commit entspricht inhaltlich dem ersten veröffentlichten Stand. Die Abweichung 44 vs. 43 Fragen lässt sich über die Historie nicht erklären.
- Eine Frage hat zwei Referenzabfragen („Return agents and the policies they have sold … loss payment amount …“). Beide liefern dasselbe Ergebnis, die Bedingung aus Paper 4.1 ist also erfüllt.
- Bei 3 Fragen enthält der Benchmark zwei minimal unterschiedliche Formulierungen (Leerzeichen, Zeilenumbruch). Zuordnung zu den Gold-Abfragen daher über den Inquiry-Knoten, verwendet wird jeweils die erste Formulierung (alphabetisch).
- Alle 45 Gold-SQL-Abfragen laufen nach den Anpassungen fehlerfrei (45/45); Gold-SQL und Gold-SPARQL stimmen bei 44/44 Fragen überein.
- Im Original weichen Tabelle 1 und Text beim Wert für HQHS/KG voneinander ab (38,5 % vs. 38,7 %).
- Der Datensatz ist winzig (z. B. 2 Schäden, 2 Policen). Falsche Abfragen können deshalb zufällig richtige Ergebnisse liefern (vgl. Paper 7.1).
- Kleine Quadranten (10–13 Fragen): bei 3 Läufen verschiebt eine einzelne falsche Antwort den Wert um ca. 2,5–3,3 Prozentpunkte.
- Der KG-Kontext kostet je Anfrage das ca. 1,8-Fache des SQL-Kontexts (gemessen mit GPT-4, siehe Session 2).

### Prüfung der eigenen Anpassungen (pruefe_eingriffe.py, nach Lauf 1)
- Zusätzliche Tabellen (16 außerhalb des DDL): 2 SQL-Abfragen nutzen sie (Party, Party_Role), beide falsch → kein Einfluss auf SQL-Ergebnis.
  Befund: GPT-4 errät Tabellen aus dem OMG-Modell, die nicht im Prompt stehen.
- Strenger Vergleich (Spalten nur als Ganzes vertauschbar): <Ergebnis nach Neustart eintragen>
- Codeblöcke: 44/44 (SQL) und 44/44 (SPARQL) → Original muss sie ebenfalls entfernt haben.
- DATE_DIFF in Modellabfragen: 0.
→ Der höhere SQL-Wert gegenüber dem Original ist nicht durch die eigenen Anpassungen erklärbar.

## Offene Punkte

- [ ] Betroffene CSVs zu Abweichung 4 ermitteln
- [x] Git-Historie geprüft: kein älterer Datenstand vorhanden
- [x] Hardware eingetragen
- [x] Schritt 6: Einzelfragen SQL und SPARQL mit GPT-4
- [ ] Frontier-Modell und offenes Modell festlegen (Rücksprache Prof)
- [ ] Key-Limit bei OpenRouter auf ca. 25 $ anheben
- [ ] Schritt 8: Schleife über alle Fragen, Log `results/runs.jsonl`
- [ ] Erster Durchlauf GPT-4 (1 Lauf), Kosten prüfen, dann Läufe 2 und 3
