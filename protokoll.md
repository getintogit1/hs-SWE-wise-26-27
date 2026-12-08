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

| Rolle | Modell | Anbieter / Reasoning | Status |
|---|---|---|---|
| Anker (Reproduktion) | `openai/gpt-4` über OpenRouter | OpenAI / kein Reasoning | abgeschlossen (3 Läufe) |
| Aktuelles Spitzenmodell | `openai/gpt-6.1-sol` über OpenRouter | OpenAI / „low“ (0 Denk-Tokens) | abgeschlossen (3 Läufe) |
| Offene Gewichte | `deepseek/deepseek-v4.1-flash` über OpenRouter | Parasail, fp8 / „none“ (0 Denk-Tokens) | abgeschlossen (3 Läufe) |

### Modellverfügbarkeit (Stand 25.11.2026)
- OpenAI-API direkt: `gpt-4`, `gpt-4-0613`, `gpt-4-turbo` nicht mehr verfügbar; ältestes GPT-4-Textmodell: `gpt-4o-2024-08-06`.
- OpenRouter: „OpenAI: GPT-4“ verfügbar – Kontext 8K, Wissensstand 09/2021, 30 $ / 60 $ pro Mio. Input-/Output-Tokens.
- Zurückgemeldete Version: `openai/gpt-4` (OpenRouter nennt keine Versionsnummer). Nach Kenntnisstand verwies `gpt-4` im Messzeitraum des Originals auf `gpt-4-0613`; ob OpenRouter dieselbe Version nutzt, ist nicht überprüfbar.
- Lokaler Betrieb (Ollama) verworfen: ohne GPU auf dem i5-6300U zu langsam für den SPARQL-Prompt.

## Commits (Nachvollziehbarkeit)

| Commit | Inhalt |
|---|---|
| `696c37b` | Analyseplan vor den Modellläufen festgelegt (Präregistrierung, inkl. RQ2/H2/H3) |
| `bf69d5c` | Doppeltes Protokoll entfernt |
| `413cf4e` | Session 2: Modellwahl, Einzelfragen SQL/SPARQL |
| `53a0dfd` | Benchmark-Schleife – Code-Stand von GPT-4 Lauf 1 (nach dem Lauf committet; während Lauf 1 nur Wiederholung bei 429 ergänzt) |
| `e0e9c98` | GPT-4 Lauf 1 |
| `6c84d2e` | GPT-4 Lauf 2 |
| `51d9057` | Auswertung: AOEA je Quadrant, Wilcoxon-Test, Prüfung der eigenen Anpassungen |
| `9a178c0` | GPT-4 Lauf 3: final SQL 29,5 %, KG 52,3 % |
| `c724b7e` | `run_benchmark.py`: Reasoning-Stufe als Parameter, Abbruch bei 400, Log um `finish_reason`/Denk-Tokens/Anbieter/Code-Version erweitert – Code-Stand des Sol-Laufs (nach dem Lauf committet) |
| `697ac2d` | GPT-6.1 Sol (reasoning low), 3 Läufe |
| `9c716f5` | `run_benchmark.py`: Anbieter und Quantisierung festlegbar (`--provider`, `--quant`) |
| `111b3dc` | `run_benchmark.py`: `--reasoning off`, Abbruch bei 404 |
| `655d13a` | DeepSeek V4.1 Flash (Parasail, fp8, reasoning none), 3 Läufe |
| `65884d5` | Fehlerarten-Analyse (`fehlerarten.py`) |
| `ab47b53` | `pruefe_eingriffe.py`: korrigierter strenger Vergleich (> 7 Spalten) |
| `8741896` | Lauf von `pruefe_eingriffe.py` über alle Modelle im Protokoll |
| `<hash>` | Protokoll vervollständigt (08.12.2026) |

## Sessions

### Session 1 – 25.11.2026: Schritte 1–5 (Aufbau ohne Modell)
- Repo geklont, Aufbau gesichtet (DDL, CSV, Ontologie, R2RML, Fragen).
- `build_db.py`: DDL + CSVs → `acme.db` (SQLite).
- `run_gold_sql.py`: alle Gold-SQL-Abfragen ausgeführt → **45/45 fehlerfrei** (44 Fragen, eine davon mit zwei Referenzabfragen).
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
- Lauf 2 und Lauf 3 am selben Tag; `<Unterbrechungen: ja/nein>`.
- **Gesamtkosten GPT-4: 20,41 $** (SQL 7,76 $, KG 12,65 $).
- Log-Felder `denk_tokens`, `anbieter` und `code_version` wurden erst nach den GPT-4-Läufen in `run_benchmark.py` aufgenommen; sie fehlen in allen 264 GPT-4-Einträgen. Unkritisch: GPT-4 hat keinen Denkschritt, wird über OpenRouter nur von OpenAI angeboten `<auf Modellseite geprüft am …>`, der Code-Stand ist über die Commits oben nachvollziehbar.
- Das Feld `fehler` wird nur bei Abbruch geschrieben (GPT-4: 47, Sol: 4, DeepSeek: 17 Einträge) – passt zur Fehlertabelle in Session 6.

#### Ergebnis GPT-4 (3 Läufe, AOEA in %)

| | Gesamt | LQLS | HQLS | LQHS | HQHS | Tokens/Anfrage | Tokens/korrekt | Kosten/korrekt |
|---|---|---|---|---|---|---|---|---|
| SQL (Original) | 16,7 | 25,5 | 37,4 | 0,0 | 0,0 | – | – | – |
| **SQL (Nachbau)** | **29,5** | 51,3 | 39,4 | 10,0 | 10,0 | 1.769 | 5.997 | 0,199 $ |
| KG (Original) | 54,2 | 71,1 | 66,9 | 35,7 | 38,5 | – | – | – |
| **KG (Nachbau)** | **52,3** | 59,0 | 78,8 | 30,0 | 36,7 | 3.025 | 5.784 | 0,183 $ |

Zwischenstände: nach Lauf 1 SQL 27,3 / KG 56,8; nach Lauf 1+2 SQL 28,4 / KG 52,3.

- **Wilcoxon (OEA je Frage, gepaart):** p = 0,0084; KG besser bei 18, schlechter bei 5, gleich bei 21 Fragen. Auch nach Holm-Korrektur (3 Modelle) signifikant.
- **Reproduktionskriterium (Analyseplan):** KG −1,9 Pp → erfüllt; SQL +12,8 Pp → nicht erfüllt; KG in allen Quadranten besser als SQL → erfüllt. **Ergebnis: teilweise reproduziert.**
- Abstand KG − SQL: 22,8 Pp (Original 37,5); Faktor 1,8 (Original 3,2).
- Effizienz: KG-Kontext 1,7× so viele Tokens je Anfrage, pro korrekter Antwort aber 3,5 % weniger Tokens.
- Fragen, bei denen SQL besser ist als KG (5): `<eintragen>`

#### Prüfung der korrekten SQL-Antworten in LQLS (nach Lauf 1)
- Alle 7 inhaltlich korrekt (richtige Kennungen, korrekte Joins inkl. Brückentabelle). Höherer SQL-Wert ist kein Artefakt des Vergleichs. Läufe 2 und 3 nicht manuell durchgesehen.
- Frage „claims by claim number, open/close date“: im Original (5.3) Fehler (`Claim_Identifier`), hier korrekt (`Company_Claim_Number`).

#### Prüfung der eigenen Anpassungen (`pruefe_eingriffe.py`)
- Nach Lauf 1: Zusätzliche Tabellen (16 außerhalb des DDL): 2 SQL-Abfragen nutzen sie (`Party`, `Party_Role`), beide falsch → kein Einfluss. Befund: GPT-4 errät Tabellen aus dem OMG-Modell, die nicht im Prompt stehen.
- Strenger Vergleich (Spalten nur als Ganzes vertauschbar): erste Version meldete Fehlalarme (Skriptfehler bei > 7 Spalten), korrigiert.
- Codeblöcke: 44/44 (SQL) und 44/44 (SPARQL) in Lauf 1 → Original muss sie ebenfalls entfernt haben.
- `DATE_DIFF` in Modellabfragen: 0.
- **08.12.2026, alle Modelle, 3 Läufe** (korrigierte Skriptfassung):
  - Tabellen außerhalb des DDL: GPT-4 6, DeepSeek 19, Sol 0 Läufe – keiner als korrekt gewertet.
  - Strenger Vergleich: keine Änderung.
  - `DATE_DIFF`: 0.
  - Codeblöcke: SQL 169/396, SPARQL 135/396.
  - Die zuvor im Repo liegende alte Skriptfassung lieferte 16 Fehlalarme (nur SPARQL, eine Frage, 8–10 Spalten); behoben.

→ Der höhere SQL-Wert ist nicht durch die eigenen Anpassungen erklärbar.

#### Beobachtete Fehlerarten (manuelle Durchsicht)
- SQL – erfundene Spalten (`no such column: lp.Cla…`, `er.Cla…`, `pr.Par…`) → Column Name Hallucination (Paper 5.4).
- SQL – falsche Joins (Beispiel Brückentabelle oben) → Join Hallucination.
- SQL – Dialektfehler: `YEAR()`, `ISNULL`, `DATEDIFF(DAY, …)` (MySQL/SQL Server) in SQLite nicht vorhanden → Sensitivitätsanalyse siehe Session 6.
- SQL – erratene Tabellen außerhalb des Prompts (`Party`, `Party_Role`).
- SPARQL – „Return agents and the policies …“ (LQHS) in Lauf 1 durchgehend falsch, ohne Fehlermeldung → `<Ursache eintragen oder: nicht weiter untersucht>`.

### Session 4 – 25.11.2026: GPT-6.1 Sol, Läufe 1–3
- Modell `openai/gpt-6.1-sol`, Reasoning-Stufe „low“ (niedrigste verfügbare). Test: `denk_tokens` = 0, `abbruchgrund` = „stop“, `anbieter` = OpenAI. Sol verhält sich damit wie ein Modell ohne Denkschritt → vergleichbar mit GPT-4 im Original. Begründung für die Stufe.
- Tokenzählung praktisch identisch mit GPT-4 (SPARQL-Prompt 2.840 vs. 2.841 Tokens). Kosten in Dollar werden nur innerhalb eines Modells verglichen, da Preise die Preisgestaltung der Anbieter widerspiegeln, nicht den Aufwand. Die Kosten gelten für die Preise am Messtag.
- Listenpreis laut Modellseite: `<… $ / … $ pro Mio. Input-/Output-Tokens, Stand 25.11.2026>`.
- Durchführung: `<Uhrzeit, Unterbrechungen ja/nein>`. Code-Stand: Die Änderungen an `run_benchmark.py` wurden erst nach dem Lauf als `c724b7e` committet; das Log nennt deshalb den zur Laufzeit letzten Commit `6c84d2e` (alle 264 Einträge). Der tatsächlich ausgeführte Code entspricht `c724b7e`. Die Auswertung (`51d9057`) und GPT-4 Lauf 3 (`9a178c0`) wurden erst danach committet.
- Befund Formatierung: Sol hält sich an „return just the query“ – in 0 von 264 Antworten ein Markdown-Codeblock (GPT-4: 264/264).
- **Gesamtkosten Sol: 1,10 $.**

#### Ergebnis GPT-6.1 Sol (3 Läufe, AOEA in %)

| | Gesamt | LQLS | HQLS | LQHS | HQHS | Tokens/Anfrage | Tokens/korrekt |
|---|---|---|---|---|---|---|---|
| SQL | **34,8** | 61,5 | 42,4 | 10,0 | 16,7 | 1.851 | 5.319 |
| KG | **66,7** | 76,9 | 75,8 | 63,3 | 46,7 | 3.035 | 4.550 |

- Wilcoxon (OEA je Frage, gepaart): KG besser bei 18, schlechter bei 0, gleich bei 26 Fragen; p = 0,0001 → nach Holm signifikant.
- Abstand KG − SQL: 31,9 Pp. KG pro korrekter Antwort 14,5 % weniger Tokens.

### DeepSeek V4.1 Flash – Wahl des Anbieters (25.11.2026)
- Novita (fp8): Denkmodus nicht abschaltbar – „none“, „off“ und „low“ wirkungslos (118–863 Denk-Tokens im Test), obwohl der Anbieter im OpenRouter-Filter „Reasoning effort: None“ gelistet ist.
- Together, Fireworks: kein Endpunkt mit fp8 + Reasoning „none“ (404).
- Parasail (fp8, 0,30 $ / 1,20 $, kein Rabatt): „none“ wirkt, 0 Denk-Tokens → gewählt.
- Damit antworten alle drei Modelle ohne Denkschritt (GPT-4: kein Reasoning; Sol: „low“ = 0; DeepSeek: „none“ = 0).
- Befund: Der Filter bei OpenRouter zeigt, welche Parameter ein Anbieter annimmt, nicht ob er sie umsetzt → Kontrolle über `denk_tokens` im Log nötig.

### Session 5 – 25.11.2026: DeepSeek V4.1 Flash, Läufe 1–3
- Anbieter Parasail, fp8, Reasoning „none“ (siehe oben).
- Modellversion laut Log (`model_gemeldet`): `<eintragen>`. Lizenz der Gewichte: MIT (Model Card Hugging Face, abgerufen 08.12.2026).
- Durchführung: `<Uhrzeit, Unterbrechungen ja/nein>`. Code-Stand laut Log: `111b3dc` (alle 264 Einträge) – vor dem Lauf committet.
- Formatierung: Codeblock in 28 % der SQL- (37/132) und 2 % der SPARQL-Antworten (3/132).
- Ein SPARQL-Lauf bricht in rdflib mit `NotBoundError` ab (einziger SPARQL-Abbruch über alle Modelle).
- **Gesamtkosten DeepSeek: 0,06 $.**

#### Ergebnis DeepSeek V4.1 Flash (3 Läufe, AOEA in %)

| | Gesamt | LQLS | HQLS | LQHS | HQHS | Tokens/Anfrage | Tokens/korrekt |
|---|---|---|---|---|---|---|---|
| SQL | **28,0** | 38,5 | 36,4 | 6,7 | 26,7 | 1.859 | 6.639 |
| KG | **62,9** | 76,9 | 63,6 | 33,3 | 73,3 | 3.439 | 5.467 |

- Wilcoxon: KG besser bei 19, schlechter bei 0, gleich bei 25 Fragen; p = 0,0001 → nach Holm signifikant.
- Abstand KG − SQL: 34,9 Pp. KG pro korrekter Antwort 17,7 % weniger Tokens.

### Session 6 – `<Datum>`: Auswertung über alle Modelle

#### Hypothese H1 (Kriterium aus `696c37b`)
- KG signifikant besser bei 3 von 3 Modellen (Holm-Schwellen 0,017 / 0,025 / 0,05; alle p ≤ 0,0084).
- Abstand bei aktuellen Modellen (31,9 / 34,9 Pp) kleiner als im Original (37,5 Pp) → **H1 formal bestätigt.**
- Aber: Innerhalb des eigenen Aufbaus wächst der Abstand gegenüber GPT-4 (22,8 Pp). SQL bleibt bei 28,0–34,8 %, KG steigt auf 62,9–66,7 %.

#### Fehlerarten (`fehlerarten.py`, Anteil an 132 Läufen je Zeile, in %)

| Modell | Bed. | korrekt | falsches Ergebnis | erfundene Spalte/Tabelle | Dialekt | Syntax/sonst. |
|---|---|---|---|---|---|---|
| GPT-4 | SQL | 29,5 | 34,8 | 27,3 | 6,1 | 2,3 |
| GPT-4 | KG | 52,3 | 47,7 | 0 | 0 | 0 |
| Sol | SQL | 34,8 | 62,1 | 0 | 3,0 | 0 |
| Sol | KG | 66,7 | 33,3 | 0 | 0 | 0 |
| DeepSeek | SQL | 28,0 | 59,8 | 9,1 | 3,0 | 0 |
| DeepSeek | KG | 62,9 | 36,4 | 0 | 0 | 0,8 |

- Befund: Fehler werden bei SQL mit neueren Modellen nicht seltener, sondern unauffälliger (erfundene Spalten → ausführbare, falsche Abfragen).
- Zählweise: Abfragen mit Tabellen außerhalb des DDL (Abweichung 5; GPT-4 6, DeepSeek 19, Sol 0 Läufe) laufen und zählen als „falsches Ergebnis“; keine davon korrekt.
- Dialekt-Obergrenze (alle Dialektfehler als korrekt gezählt): SQL höchstens 35,6 % (GPT-4), 37,9 % (Sol), 31,1 % (DeepSeek) → Dialekt erklärt den Abstand zu KG nicht.

#### Codeblöcke über alle Modelle
- GPT-4: 264/264 · Sol: 0/264 · DeepSeek: 37/132 (SQL), 3/132 (SPARQL).

## Abweichungen vom Original

| # | Abweichung | Grund | Auswirkung |
|---|---|---|---|
| 1 | SQLite statt Original-Datenbank | Das Paper nennt das System nicht (anonymisiert) | Dialektunterschiede möglich |
| 2 | `NOT NULL` beim Anlegen gelockert | Beispieldaten verletzen die Bedingung | keine, das Modell bekommt das Original-DDL |
| 3 | `decimal` als `REAL` angelegt | SQLite würde sonst ganzzahlig teilen (Loss Ratio 0 statt 0,68) | keine, korrigiert einen Rechenfehler |
| 4 | Doppelte Spaltennamen in CSVs: erstes Vorkommen behalten | Fehler in den Daten | nicht einzeln geprüft; betroffene Dateien: `<eintragen>` |
| 5 | Weitere CSV-Tabellen ohne DDL geladen | werden für das Mapping gebraucht | geprüft: keine korrekte Abfrage betroffen (GPT-4 6, DeepSeek 19, Sol 0 Läufe nutzen sie, alle falsch) |
| 6 | `#`-Kommentare zu `--` | MySQL/data.world-Dialekt | keine |
| 7 | `DATE_DIFF` als Python-Funktion nachgebildet | data.world-Dialekt | geprüft: von keinem Modell genutzt |
| 8 | Mapping korrigiert: `PolicyHolder-{id}` → `Policy-Holder-{id}` | Inkonsistenz im veröffentlichten R2RML | ohne Korrektur 7 Fragen über den KG unlösbar |
| 9 | Tabellennamen im Mapping gekürzt | data.world-spezifische Namen | keine |
| 10 | Knowledge Graph lokal materialisiert statt virtualisiert | Paper 3.3 erlaubt beides | Latenz nicht mit Original vergleichbar |
| 11 | `SERVICE … { }`-Klammer aus SPARQL entfernt | Daten liegen im lokalen Graph | keine |
| 12 | `fn:date_diff` (SPARQL) nachgebildet | data.world-Dialekt | keine |
| 13 | Markdown-Codeblöcke vor der Ausführung entfernt | Umgang im Original nicht beschrieben; GPT-4 setzt sie in 100 % der Fälle | entspricht vermutlich dem Original (sonst GPT-4 bei 0 %) |
| 14 | Zeilenumbrüche im Prompt aus Abb. 2/3 abgeleitet | Paper gibt Prompts nur als Abbildung | vermutlich keine |
| 15 | GPT-4 über OpenRouter statt direkt über OpenAI | Original-GPT-4 bei OpenAI nicht mehr verfügbar | genaue Modellversion nicht überprüfbar |
| 16 | Rate-Limit-Fehler (429) wiederholt statt als Fehlschlag gewertet | Problem des Zugangs, nicht des Modells | keine |

Hinweis: Im Paper sind dieselben 16 Abweichungen thematisch gruppiert und daher anders nummeriert (Paper-Tabelle „Vollständige Liste der Abweichungen“).

## Befunde zum Original

- Im Repo stehen 44 Fragen, im Paper 43; über die Git-Historie nicht erklärbar (Daten am 13.11.2023 in einem Schritt veröffentlicht, danach nur README/Lizenz geändert).
- Eine Frage hat zwei Referenzabfragen; beide liefern dasselbe Ergebnis (Bedingung aus Paper 4.1 erfüllt).
- Bei 3 Fragen zwei minimal unterschiedliche Formulierungen; Zuordnung über den Inquiry-Knoten, erste Formulierung (alphabetisch).
- Inkonsistenz im veröffentlichten R2RML-Mapping (`PolicyHolder` vs. `Policy-Holder`).
- Gold-Abfragen im data.world-Dialekt (`#`-Kommentare, `DATE_DIFF`, `fn:date_diff`).
- Tabelle 1 und Text des Originals weichen bei HQHS/KG ab (38,5 % vs. 38,7 %).
- Datensatz winzig (2 Schäden, 2 Policen) → zufällig korrekte Ergebnisse möglich (Beispiel aus Test: `COUNT(*) FROM Claim` beantwortet auch „How many policies“ korrekt).
- Kleine Quadranten (10–13 Fragen): eine falsche Antwort verschiebt den Wert um ca. 2,5–3,3 Pp (bei 3 Läufen).
- Die Autoren waren zum Zeitpunkt der Veröffentlichung beim Knowledge-Graph-Anbieter data.world tätig; Benchmark und Ausführungsumgebung basierten auf dessen Plattform.

## Abweichung vom Analyseplan

- Die in `696c37b` vorab festgelegte rollenbasierte Erweiterung (RQ2, Hypothesen H2 und H3) wurde aus Zeitgründen nicht durchgeführt, um RQ1 vollständig mit statistischer Prüfung, Effizienz- und Fehleranalyse zu beantworten. Das Design ist im Paper unter „Zukünftige Arbeiten“ beschrieben.

## Offene Punkte

- [x] GPT-4 Läufe 1–3, Sol und DeepSeek je 3 Läufe
- [x] `pruefe_eingriffe.py` (korrigiert) über alle Modelle
- [x] Fehleranalyse und Dialekt-Sensitivität
- [ ] Commits für GPT-4 Lauf 3, Sol, DeepSeek und Auswertung eintragen
- [ ] Betroffene CSVs zu Abweichung 4 ermitteln (im Paper: „nicht einzeln geprüft“)
- [ ] Die 5 Fragen, bei denen SQL bei GPT-4 besser ist, eintragen
- [ ] ~~Teilweise korrekte Antworten zählen~~ – verworfen (nicht Teil der Auswertung)
