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
| Anker (Reproduktion) | `openai/gpt-4` über OpenRouter | **abgeschlossen (3 Läufe)** |
| Frontier | `…` | offen |
| Offenes Modell | `…` | offen (über OpenRouter, da lokal keine GPU) |

### Modellverfügbarkeit (Stand 25.11.2026)
- OpenAI-API direkt: `gpt-4`, `gpt-4-0613`, `gpt-4-turbo` nicht mehr verfügbar; ältestes GPT-4-Textmodell: `gpt-4o-2024-08-06`.
- OpenRouter: „OpenAI: GPT-4“ verfügbar – Kontext 8K, Wissensstand 09/2021, 30 $ / 60 $ pro Mio. Input-/Output-Tokens.
- Zurückgemeldete Version: `openai/gpt-4` (OpenRouter nennt keine Versionsnummer). Nach Kenntnisstand verwies `gpt-4` im Messzeitraum des Originals auf `gpt-4-0613`; ob OpenRouter dieselbe Version nutzt, ist nicht überprüfbar.
- Lokaler Betrieb (Ollama) verworfen: ohne GPU auf dem i5-6300U zu langsam für den SPARQL-Prompt.

## Commits (Nachvollziehbarkeit)

| Commit | Inhalt |
|---|---|
| `696c37b` | Analyseplan vor den Modellläufen festgelegt (Präregistrierung) |
| `bf69d5c` | Doppeltes Protokoll entfernt |
| `413cf4e` | Session 2: Modellwahl, Einzelfragen SQL/SPARQL |
| `53a0dfd` | Benchmark-Schleife – Code-Stand von GPT-4 Lauf 1 (nach dem Lauf committet; während Lauf 1 nur Wiederholung bei 429 ergänzt) |
| `e0e9c98` | GPT-4 Lauf 1 |
| `6c84d2e` | GPT-4 Lauf 2 |
| `…` | GPT-4 Lauf 3 **(noch committen)** |

## Sessions

### Session 1 – 25.11.2026: Schritte 1–5 (Aufbau ohne Modell)
- Repo geklont, Aufbau gesichtet (DDL, CSV, Ontologie, R2RML, Fragen).
- `build_db.py`: DDL + CSVs → `acme.db` (SQLite).
- `run_gold_sql.py`: alle Gold-SQL-Abfragen ausgeführt → **45/45 fehlerfrei**.
- `build_kg.py`: eigener R2RML-Prozessor, Datenbank + Mapping → `acme.nt` (**228 Tripel**); Kontrolle: 2 Schäden im Graph = 2 Schäden in der Datenbank.
- `helfer.py`: Fragen laden (über Inquiry-Knoten), Dialekt-Anpassungen, Ergebnisvergleich; Vergleich mit Beispiel aus Paper-Anhang 9.1 getestet.
- `validate.py`: **Gold-SQL und Gold-SPARQL liefern bei 44/44 Fragen dasselbe Ergebnis** → Versuchsumgebung korrekt.
- Analyseplan veröffentlicht: Commit `696c37b` (25.11.2026, 12:03).

### Session 2 – 25.11.2026: Modellwahl und Einzelfragen
- Anker festgelegt: `openai/gpt-4` über OpenRouter; OpenRouter liefert je Aufruf die tatsächlichen Kosten (`usage.cost`).
- Frage „How many claims do we have?“ mit Original-Prompts und -Parametern:

| | SQL | SPARQL (KG) |
|---|---|---|
| Prompt-Tokens | 1.565 | 2.841 |
| Antwort-Tokens | 15 | 47 |
| Kosten | 0,048 $ | 0,088 $ |
| Ergebnis | korrekt | korrekt |

- 8K-Grenze von GPT-4 unkritisch: 2.841 + 2.048 = 4.889 von 8.192 Tokens.
- Erste Fehlerbeobachtung (Testlauf): „How many claims have been placed by policy number?“, SQL falsch – Join Claim–Policy_Coverage_Detail über `Insurable_Object_Identifier` statt über die Brückentabelle `Claim_Coverage` → Join-Halluzination (Paper 5.4). SPARQL korrekt über `in:against` / `in:hasPolicy`. Diese Frage gilt als „Low Schema“, braucht aber 4 Tabellen.

### Session 3 – 25.11.2026: GPT-4, Läufe 1–3 (`run_benchmark.py`)
- Lauf 1 in 4 Teilen (Rate Limit 429, zweimal 402 trotz Guthaben – OpenRouter reserviert vorab die maximal möglichen Kosten). Durch die Neustart-Funktion fehlt nichts, nichts ist doppelt. 429-Einträge aus dem Log entfernt, ab dann Wiederholung bei 429 statt Wertung als Fehlschlag.
- Lauf 2 und Lauf 3 am selben Tag. `<ob unterbrochen eintragen>`
- **Gesamtkosten GPT-4: 20,41 $** (SQL 7,76 $, KG 12,65 $).

#### Ergebnis GPT-4 (3 Läufe, AOEA in %)

| | Gesamt | LQLS | HQLS | LQHS | HQHS | Tokens/Anfrage | Kosten/korrekt |
|---|---|---|---|---|---|---|---|
| SQL (Original) | 16,7 | 25,5 | 37,4 | 0,0 | 0,0 | – | – |
| **SQL (Nachbau)** | **29,5** | 51,3 | 39,4 | 10,0 | 10,0 | 1.769 | 0,199 $ |
| KG (Original) | 54,2 | 71,1 | 66,9 | 35,7 | 38,5 | – | – |
| **KG (Nachbau)** | **52,3** | 59,0 | 78,8 | 30,0 | 36,7 | 3.025 | 0,183 $ |

Zwischenstände: nach Lauf 1 SQL 27,3 / KG 56,8; nach Lauf 1+2 SQL 28,4 / KG 52,3.

- **Wilcoxon (OEA je Frage, gepaart):** p = 0,0084; KG besser bei 18, schlechter bei 5, gleich bei 21 Fragen. Auch nach Holm-Korrektur (3 Modelle) signifikant.
- **Reproduktionskriterium (Analyseplan):** KG −1,9 Pp → erfüllt; SQL +12,8 Pp → nicht erfüllt; KG in allen Quadranten besser als SQL → erfüllt. **Ergebnis: teilweise reproduziert.**
- Abstand KG − SQL: 22,8 Pp (Original 37,5); Faktor 1,8 (Original 3,2).
- Effizienz: KG-Kontext 1,7× so viele Tokens je Anfrage, pro korrekter Antwort aber günstiger.
- Fragen, bei denen SQL besser ist als KG: `<5 Fragen eintragen>`

#### Prüfung der korrekten SQL-Antworten in LQLS (nach Lauf 1)
- Alle 7 inhaltlich korrekt (richtige Kennungen, korrekte Joins inkl. Brückentabelle). Höherer SQL-Wert ist kein Artefakt des Vergleichs.
- Frage „claims by claim number, open/close date“: im Original (5.3) Fehler (`Claim_Identifier`), hier korrekt (`Company_Claim_Number`).

#### Prüfung der eigenen Anpassungen (`pruefe_eingriffe.py`)
- Zusätzliche Tabellen (16 außerhalb des DDL): 2 SQL-Abfragen nutzen sie (`Party`, `Party_Role`), beide falsch → kein Einfluss. Befund: GPT-4 errät Tabellen aus dem OMG-Modell, die nicht im Prompt stehen.
- Strenger Vergleich (Spalten nur als Ganzes vertauschbar): erste Version meldete 2 Fehlalarme (Skriptfehler bei > 7 Spalten), korrigiert. Ergebnis der korrigierten Version über 3 Läufe: `<eintragen>`
- Codeblöcke: 44/44 (SQL) und 44/44 (SPARQL) in Lauf 1 → Original muss sie ebenfalls entfernt haben.
- `DATE_DIFF` in Modellabfragen: 0.
→ Der höhere SQL-Wert ist nicht durch die eigenen Anpassungen erklärbar.

08.12.2026: pruefe_eingriffe.py für alle drei Modelle ausgeführt. Tabellen außerhalb des DDL: GPT-4 6, DeepSeek 19, Sol 0 Läufe, keiner korrekt. Strenger Vergleich: keine Änderung. DATE_DIFF: 0. Zuvor im Repo liegende alte Skriptfassung lieferte Fehlalarme bei >7 Spalten (nur SPARQL, eine Frage); behoben.

#### Beobachtete Fehlerarten (vorläufig, für die Fehleranalyse)
- SQL – erfundene Spalten (`no such column: lp.Cla…`, `er.Cla…`, `pr.Par…`) → Column Name Hallucination (Paper 5.4).
- SQL – falsche Joins (Beispiel Brückentabelle oben) → Join Hallucination.
- SQL – Dialektfehler: `YEAR()`, `ISNULL`, `DATEDIFF(DAY, …)` (MySQL/SQL Server) in SQLite nicht vorhanden → Sensitivitätsanalyse geplant.
- SQL – erratene Tabellen außerhalb des Prompts (`Party`, `Party_Role`).
- SPARQL – „Return agents and the policies …“ (LQHS) in Lauf 1 durchgehend falsch, ohne Fehlermeldung → manuell prüfen (Pfad, Kennung statt Label?).

## Abweichungen vom Original

| # | Abweichung | Grund | Auswirkung |
|---|---|---|---|
| 1 | SQLite statt Original-Datenbank | Das Paper nennt das System nicht (anonymisiert) | Dialektunterschiede möglich |
| 2 | `NOT NULL` beim Anlegen gelockert | Beispieldaten verletzen die Bedingung | keine, das Modell bekommt das Original-DDL |
| 3 | `decimal` als `REAL` angelegt | SQLite würde sonst ganzzahlig teilen (Loss Ratio 0 statt 0,68) | keine, korrigiert einen Rechenfehler |
| 4 | Doppelte Spaltennamen in CSVs: erstes Vorkommen behalten | Fehler in den Daten | betroffene Dateien: `…` |
| 5 | Weitere CSV-Tabellen ohne DDL geladen | werden für das Mapping gebraucht | geprüft: kein Einfluss auf SQL-Ergebnis |
| 6 | `#`-Kommentare zu `--` | MySQL/data.world-Dialekt | keine |
| 7 | `DATE_DIFF` als Python-Funktion nachgebildet | data.world-Dialekt | geprüft: von keinem Modell genutzt |
| 8 | Mapping korrigiert: `PolicyHolder-{id}` → `Policy-Holder-{id}` | Inkonsistenz im veröffentlichten R2RML | ohne Korrektur 7 Fragen über den KG unlösbar |
| 9 | Tabellennamen im Mapping gekürzt | data.world-spezifische Namen | keine |
| 10 | Knowledge Graph lokal materialisiert statt virtualisiert | Paper 3.3 erlaubt beides | Latenz nicht mit Original vergleichbar |
| 11 | `SERVICE … { }`-Klammer aus SPARQL entfernt | Daten liegen im lokalen Graph | keine |
| 12 | `fn:date_diff` (SPARQL) nachgebildet | data.world-Dialekt | keine |
| 13 | Markdown-Codeblöcke vor der Ausführung entfernt | GPT-4 setzt sie in 100 % der Fälle | entspricht vermutlich dem Original (sonst 0 %) |
| 14 | Zeilenumbrüche im Prompt aus Abb. 2/3 abgeleitet | Paper gibt Prompts nur als Abbildung | vermutlich keine |
| 15 | GPT-4 über OpenRouter statt direkt über OpenAI | Original-GPT-4 bei OpenAI nicht mehr verfügbar | genaue Modellversion nicht überprüfbar |
| 16 | Rate-Limit-Fehler (429) wiederholt statt als Fehlschlag gewertet | Problem des Zugangs, nicht des Modells | keine |

## Befunde zum Original

- Im Repo stehen 44 Fragen, im Paper 43; über die Git-Historie nicht erklärbar (Daten am 13.11.2023 in einem Schritt veröffentlicht, danach nur README/Lizenz geändert).
- Eine Frage hat zwei Referenzabfragen; beide liefern dasselbe Ergebnis (Bedingung aus Paper 4.1 erfüllt).
- Bei 3 Fragen zwei minimal unterschiedliche Formulierungen; Zuordnung über den Inquiry-Knoten, erste Formulierung (alphabetisch).
- Inkonsistenz im veröffentlichten R2RML-Mapping (`PolicyHolder` vs. `Policy-Holder`).
- Gold-Abfragen im data.world-Dialekt (`#`-Kommentare, `DATE_DIFF`, `fn:date_diff`).
- Tabelle 1 und Text des Originals weichen bei HQHS/KG ab (38,5 % vs. 38,7 %).
- Datensatz winzig (2 Schäden, 2 Policen) → zufällig korrekte Ergebnisse möglich (Beispiel aus Test: `COUNT(*) FROM Claim` beantwortet auch „How many policies“ korrekt).
- Kleine Quadranten (10–13 Fragen): eine falsche Antwort verschiebt den Wert um ca. 2,5–3,3 Pp (bei 3 Läufen).




Neuer Befund: GPT-6.1 Sol hält sich an „return just the query“. Die Antwort kommt ohne Codeblock. GPT-4 hatte in 100 % der Fälle einen gesetzt. Das ist eine schöne Beobachtung, wie sich die Modelle bei der Befolgung von Anweisungen entwickelt haben. Notier es im Protokoll. Die Prüfung lässt sich später mit pruefe_eingriffe.py zählen, Punkt 3.


Technisch passt jetzt alles:

abbruchgrund: "stop": Die Antworten werden nicht abgeschnitten.
denk_tokens: 0: Bei „low“ denkt Sol hier gar nicht nach. Damit verhält es sich wie ein Modell ohne Reasoning, also genau wie GPT-4 im Original. Das macht den Vergleich sauber. Notier das im Protokoll als Begründung für die Stufe.
anbieter: "OpenAI": OpenRouter leitet direkt an OpenAI weiter.

Der Hauptlauf kostet etwa 1,60 $

Aus deinem Log nachgerechnet: Eine SQL-Anfrage mit 1.565 Tokens kostet bei Sol etwa 0,004 $, bei GPT-4 0,048 $. Sol ist also pro Token rund 12-mal billiger, obwohl es viel neuer und leistungsfähiger ist. Den genauen Listenpreis von Sol siehst du auf der Modellseite. Trag ihn ins Protokoll ein.

Was das für dein Paper bedeutet

Das ist ein wichtiger Punkt für deinen Effizienz-Teil: Kosten in Dollar sind kein gutes Maß, um Modelle miteinander zu vergleichen. Sie spiegeln die Preispolitik der Anbieter wider, nicht den tatsächlichen Aufwand. Deshalb gilt:

Hauptmaß für Effizienz sind Tokens. Bei dir passt das besonders gut: Sol und GPT-4 zählen fast gleich (2.840 gegenüber 2.841 Prompt-Tokens beim SPARQL-Prompt). Die Tokenzahlen sind hier also sogar über die Modelle hinweg vergleichbar.
Dollar nur innerhalb eines Modells vergleichen, also SQL gegen KG. Dort ist der Preis pro Token gleich, und „Kosten pro korrekter Antwort“ ist aussagekräftig.
Ein Satz für die Threats to Validity: Die gemessenen Kosten gelten für die Preise am Messtag und können sich jederzeit ändern.


### DeepSeek V4.1 Flash – Wahl des Anbieters (25.11.2026)
- Novita (fp8): Denkmodus nicht abschaltbar – "none", "off" und "low" wirkungslos (118–863 Denk-Tokens im Test),
  obwohl der Anbieter im OpenRouter-Filter "Reasoning effort: None" gelistet ist.
- Together, Fireworks: kein Endpunkt mit fp8 + Reasoning "none" (404).
- Parasail (fp8, 0,30 $ / 1,20 $, kein Rabatt): "none" wirkt, 0 Denk-Tokens → gewählt.
- Damit antworten alle drei Modelle ohne Denkschritt (GPT-4: kein Reasoning; Sol: "low" = 0; DeepSeek: "none" = 0).
- Befund: Der Filter bei OpenRouter zeigt, welche Parameter ein Anbieter annimmt, nicht ob er sie umsetzt → Kontrolle über denk_tokens im Log nötig.
