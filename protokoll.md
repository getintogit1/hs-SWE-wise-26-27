# Replikationsprotokoll – Sequeda et al. (GRADES-NDA '24)

## Umgebung

| | Wert |
|---|---|
| Benchmark-Commit | `0b75eb62eaf7ea315a863cd7611ebc908149f7e0` |
| Stand des Commits | Tue Nov 14 11:05:04 2023 -0600 |
| Python | 3.10.12 |
| SQLite / rdflib | 3.37.2 / 7.6.0 |
| Betriebssystem | Linux 5.15.0-171-generic, x86_64, glibc 2.35 |
| Hardware (für Ollama) | CPU: `…` · RAM: `…` · GPU: `…` |

## Benchmark-Umfang

| Quadrant | Fragen |
|---|---|
| LQLS (Low Question / Low Schema) | 13 |
| HQLS (High Question / Low Schema) | 11 |
| LQHS (Low Question / High Schema) | 10 |
| HQHS (High Question / High Schema) | 10 |
| **Gesamt** | **44** |

## Sessions

### Session 1 – 25.11.2026: Schritte 1–5 (Aufbau ohne Modell)

- Repo geklont, Aufbau gesichtet (DDL, CSV, Ontologie, R2RML, Fragen).
- `build_db.py`: DDL + CSVs → `acme.db` (SQLite).
- `run_gold_sql.py`: alle Gold-SQL-Abfragen ausgeführt → **45/45 fehlerfrei**.
- `build_kg.py`: eigener R2RML-Prozessor, Datenbank + Mapping → `acme.nt` (**228 Tripel**); Kontrolle: 2 Schäden im Graph = 2 Schäden in der Datenbank.
- `helfer.py`: Fragen laden (über Inquiry-Knoten), Dialekt-Anpassungen, Ergebnisvergleich; Vergleich mit Beispiel aus Paper-Anhang 9.1 getestet (richtig/falsch korrekt erkannt).
- `validate.py`: **Gold-SQL und Gold-SPARQL liefern bei 44/44 Fragen dasselbe Ergebnis** → Versuchsumgebung korrekt.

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

## Befunde

- Im Repo stehen 44 Fragen, im Paper 43.
- **Git-Historie:** Der erste Commit (12.10.2023, während des Messzeitraums 20.09.–13.10.2023) enthält nur eine README. Daten, Fragen und Ontologie wurden am 13.11.2023 in einem Schritt veröffentlicht (`41ae53a`), das R2RML-Mapping kurz danach (`3faadd5`). Spätere Commits ändern nur README und Lizenz. Ein älterer Datenstand existiert also nicht; der verwendete Commit entspricht inhaltlich dem ersten veröffentlichten Stand. Die Abweichung 44 vs. 43 Fragen lässt sich über die Historie nicht erklären.
- Eine Frage hat zwei Referenzabfragen („Return agents and the policies they have sold … loss payment amount …“). Beide liefern dasselbe Ergebnis, die Bedingung aus Paper 4.1 ist also erfüllt.
- Bei 3 Fragen enthält der Benchmark zwei minimal unterschiedliche Formulierungen (Leerzeichen, Zeilenumbruch). Zuordnung zu den Gold-Abfragen daher über den Inquiry-Knoten, verwendet wird jeweils die erste Formulierung (alphabetisch).
- Alle 45 Gold-SQL-Abfragen laufen nach den Anpassungen fehlerfrei (45/45); Gold-SQL und Gold-SPARQL stimmen bei 44/44 Fragen überein.
- Der Datensatz ist winzig (z. B. 2 Schäden, 2 Policen). Falsche Abfragen können deshalb zufällig richtige Ergebnisse liefern (vgl. Paper 7.1).
- Kleine Quadranten (10–13 Fragen): bei 3 Läufen verschiebt eine einzelne falsche Antwort den Wert um ca. 2,5–3,3 Prozentpunkte.

## Offene Punkte

- [ ] Betroffene CSVs zu Abweichung 4 ermitteln
- [x] Git-Historie geprüft: kein älterer Datenstand vorhanden
- [ ] Hardware eintragen (CPU, RAM, GPU)
- [ ] Schritt 6: erstes Modell (Ollama) – ein Prompt, eine Antwort
