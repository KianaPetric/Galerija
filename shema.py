import sqlite3 as dbapi
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = "muzej.db"

SQL_SHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS umetnik (
    id_umetnika INTEGER PRIMARY KEY,
    ime TEXT NOT NULL,
    priimek TEXT NOT NULL,
    leto_rojstva INTEGER,
    leto_smrti INTEGER,
    drzavljanstvo TEXT,
    CHECK (leto_smrti IS NULL OR leto_rojstva IS NULL OR leto_smrti >= leto_rojstva)
);

CREATE TABLE IF NOT EXISTS tehnika (
    id_tehnike INTEGER PRIMARY KEY,
    kategorija TEXT NOT NULL,
    marin TEXT
);

CREATE TABLE IF NOT EXISTS kustos (
    id_kustosa INTEGER PRIMARY KEY,
    ime TEXT,
    priimek TEXT,
    e_posta TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS zbirka (
    id_zbirke INTEGER PRIMARY KEY,
    ime TEXT NOT NULL UNIQUE,
    opis TEXT,
    obdobje TEXT,
    id_kustosa INTEGER,
    FOREIGN KEY (id_kustosa) REFERENCES kustos(id_kustosa)
);

CREATE TABLE IF NOT EXISTS razstava (
    id_razstave INTEGER PRIMARY KEY,
    naslov TEXT NOT NULL,
    datum_zacetka TEXT NOT NULL,
    datum_konca TEXT,
    lokacija_dvorana TEXT,
    id_kustosa INTEGER,
    CHECK (datum_konca IS NULL OR datum_konca >= datum_zacetka),
    FOREIGN KEY (id_kustosa) REFERENCES kustos(id_kustosa)
);

CREATE TABLE IF NOT EXISTS umetnina (
    sifra_id INTEGER PRIMARY KEY,
    naslov TEXT NOT NULL,
    opis TEXT,
    kraj TEXT,
    leto_zacetka INTEGER,
    leto_konca INTEGER,
    id_umetnika INTEGER,
    id_tehnike INTEGER,
    id_zbirke INTEGER,
    id_razstave INTEGER,
    CHECK (leto_konca IS NULL OR leto_zacetka IS NULL OR leto_konca >= leto_zacetka),
    FOREIGN KEY (id_umetnika) REFERENCES umetnik(id_umetnika),
    FOREIGN KEY (id_tehnike) REFERENCES tehnika(id_tehnike),
    FOREIGN KEY (id_zbirke) REFERENCES zbirka(id_zbirke),
    FOREIGN KEY (id_razstave) REFERENCES razstava(id_razstave)
);

CREATE TABLE IF NOT EXISTS podatki_o_restavraciji (
    id_posega INTEGER PRIMARY KEY,
    datum TEXT NOT NULL,
    opis_posega TEXT,
    restavrator TEXT,
    sifra_id_umetnine INTEGER NOT NULL,
    id_kustosa INTEGER,
    FOREIGN KEY (sifra_id_umetnine) REFERENCES umetnina(sifra_id),
    FOREIGN KEY (id_kustosa) REFERENCES kustos(id_kustosa)
);
"""


def ustvari_tabele(pot_do_baze: str = BAZA) -> None:
  conn = dbapi.connect(pot_do_baze)
  try:
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SQL_SHEMA)
    conn.commit()
    print("Tabele po ER diagramu so uspešno ustvarjene.")
  finally:
    conn.close()


if __name__ == "__main__":
  ustvari_tabele()