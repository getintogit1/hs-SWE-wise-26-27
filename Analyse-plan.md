# Analyseplan (vor den Modellläufen festgelegt)

## RQ1
- Metrik: AOEA gesamt und je Quadrant, SQL vs. KG, je Modell
- Test: Wilcoxon-Vorzeichen-Rang-Test auf OEA je Frage, gepaart, α = 0,05, Holm-korrigiert
- Reproduktion gelungen: GPT-4 bzw. Nachfolger weicht ≤ 10 Prozentpunkte vom Original ab
  und KG ist in allen Quadranten besser als SQL (wie im original)
- H1 bestätigt: KG für ≥ 2 von 3 Modellen signifikant besser und Abstand < 37,5 Pp

## RQ2
- H2 bestätigt: Leckrate R-Prompt > 0, R-Filter = 0 %, Über-Restriktion R-Filter höher
- H3 bestätigt: R-Filter benötigt im Mittel weniger Input-Tokens je Anfrage

## Parameter
- Prompts wörtlich aus dem Original; max_tokens 2048, n 1, temperature 0,3; 3 Läufe je Frage
