import csv, re, sqlite3
from pathlib import Path

SRC = Path("cwd-benchmark-data/ACME_Insurance")
DB = Path("acme.db")

DB.unlink(missing_ok=True)  # bei jedem Start frisch anfangen
con = sqlite3.connect(DB)


# 2b) Tabellen aus dem DDL anlegen
ddl = (SRC / "DDL" / "ACME_small.ddl").read_text()

for stmt in re.split(r"(?=CREATE TABLE)", ddl):
    if not stmt.strip():
        continue
    stmt = stmt.replace("NOT NULL", "NULL")  # Fix 1
    stmt = re.sub(r"decimal\(\d+,\s*\d+\)", "REAL", stmt, flags=re.I)  # Fix 3
    con.execute(stmt)

print(con.execute("SELECT name FROM sqlite_master").fetchall())


# CSVs laden
existing = {r[0].lower() for r in con.execute("SELECT name FROM sqlite_master")}

for f in sorted((SRC / "data").glob("*.csv")):
    with f.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header, data = rows[0], rows[1:]

    # Fix 2: doppelte Spaltennamen -> nur das erste Vorkommen behalten
    keep, seen = [], set()
    for i, col in enumerate(header):
        if col.lower() not in seen:
            keep.append(i)
            seen.add(col.lower())
    header = [header[i] for i in keep]
    data = [[(r[i] if i < len(r) and r[i] != "" else None) for i in keep] for r in data]
    if len(keep) < len(rows[0]):
        print("Doppelte Spalten in", f.name)
    cols = ", ".join(
        f'"{c}"' for c in header
    )  # Anführungszeichen: manche Namen haben Leerzeichen
    if f.stem.lower() not in existing:
        con.execute(f'CREATE TABLE "{f.stem}" ({cols})')
    con.executemany(
        f'INSERT INTO "{f.stem}" ({cols}) VALUES ({", ".join("?" * len(header))})', data
    )

con.commit()


# prüfen
for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    print(f"{t:30} {n} Zeilen")
