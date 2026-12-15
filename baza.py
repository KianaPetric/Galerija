import csv
import sqlite3 as dbapi
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = "galerija.db"
PARAM_FMT = ":{}"


def ustvari_povezavo(pot_do_baze: str = BAZA) -> dbapi.Connection:
  conn = dbapi.connect(pot_do_baze)
  conn.execute("PRAGMA foreign_keys = ON;")
  return conn


class Tabela:
  ime = None
  podatki = None

  def __init__(self, conn):
    self.conn = conn

  def ustvari(self):
    raise NotImplementedError

  def izbrisi(self):
    self.conn.execute(f"DROP TABLE IF EXISTS {self.ime};")

  def izprazni(self):
    self.conn.execute(f"DELETE FROM {self.ime};")

  def uvozi(self, encoding="UTF-8"):
    if self.podatki is None:
      return
    with open(self.podatki, encoding=encoding, newline="") as datoteka:
      podatki = csv.reader(datoteka)
      stolpci = next(podatki)
      for vrstica in podatki:
        vrstica = {
            k: (None if v == "" else v) for k, v in zip(stolpci, vrstica)
        }
        self.dodaj_vrstico(**vrstica)

  def dodajanje(self, stolpci=None):
    return f"""
            INSERT INTO {self.ime} ({", ".join(stolpci)})
            VALUES ({", ".join(PARAM_FMT.format(s) for s in stolpci)});
        """

  def dodaj_vrstico(self, **podatki):
    podatki = {
        kljuc: vrednost
        for kljuc, vrednost in podatki.items()
        if vrednost is not None
    }
    if not podatki:
      return None
    poizvedba = self.dodajanje(podatki.keys())
    cur = self.conn.execute(poizvedba, podatki)
    return cur.lastrowid


class Umetnik(Tabela):
  ime = "umetnik"
  podatki = "podatki/umetnik.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS umetnik (
                id_umetnika INTEGER PRIMARY KEY,
                ime TEXT NOT NULL,
                priimek TEXT NOT NULL,
                leto_rojstva INTEGER,
                leto_smrti INTEGER,
                drzavljanstvo TEXT,
                CHECK (leto_smrti IS NULL OR leto_rojstva IS NULL OR leto_smrti >= leto_rojstva)
            );
        """)


class Tehnika(Tabela):
  ime = "tehnika"
  podatki = "podatki/tehnika.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tehnika (
                id_tehnike INTEGER PRIMARY KEY,
                kategorija TEXT NOT NULL,
                marin TEXT
            );
        """)


class Kustos(Tabela):
  ime = "kustos"
  podatki = "podatki/kustos.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS kustos (
                id_kustosa INTEGER PRIMARY KEY,
                ime TEXT,
                priimek TEXT,
                e_posta TEXT UNIQUE
            );
        """)


class Zbirka(Tabela):
  ime = "zbirka"
  podatki = "podatki/zbirka.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS zbirka (
                id_zbirke INTEGER PRIMARY KEY,
                ime TEXT NOT NULL UNIQUE,
                opis TEXT,
                obdobje TEXT,
                id_kustosa INTEGER REFERENCES kustos (id_kustosa)
            );
        """)


class Razstava(Tabela):
  ime = "razstava"
  podatki = "podatki/razstava.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS razstava (
                id_razstave INTEGER PRIMARY KEY,
                naslov TEXT NOT NULL,
                datum_zacetka TEXT NOT NULL,
                datum_konca TEXT,
                lokacija_dvorana TEXT,
                id_kustosa INTEGER REFERENCES kustos (id_kustosa),
                CHECK (datum_konca IS NULL OR datum_konca >= datum_zacetka)
            );
        """)


class Umetnina(Tabela):
  ime = "umetnina"
  podatki = "podatki/umetnina.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS umetnina (
                sifra_id INTEGER PRIMARY KEY,
                naslov TEXT NOT NULL,
                opis TEXT,
                kraj TEXT,
                leto_zacetka INTEGER,
                leto_konca INTEGER,
                id_umetnika INTEGER REFERENCES umetnik (id_umetnika),
                id_tehnike INTEGER REFERENCES tehnika (id_tehnike),
                id_zbirke INTEGER REFERENCES zbirka (id_zbirke),
                id_razstave INTEGER REFERENCES razstava (id_razstave),
                CHECK (leto_konca IS NULL OR leto_zacetka IS NULL OR leto_konca >= leto_zacetka)
            );
        """)


class PodatkiORestavraciji(Tabela):
  ime = "podatki_o_restavraciji"
  podatki = "podatki/podatki_o_restavraciji.csv"

  def ustvari(self):
    self.conn.execute("""
            CREATE TABLE IF NOT EXISTS podatki_o_restavraciji (
                id_posega INTEGER PRIMARY KEY,
                datum TEXT NOT NULL,
                opis_posega TEXT,
                restavrator TEXT,
                sifra_id_umetnine INTEGER NOT NULL REFERENCES umetnina (sifra_id),
                id_kustosa INTEGER REFERENCES kustos (id_kustosa)
            );
        """)


def pripravi_tabele(conn):
  return [
      Umetnik(conn),
      Tehnika(conn),
      Kustos(conn),
      Zbirka(conn),
      Razstava(conn),
      Umetnina(conn),
      PodatkiORestavraciji(conn),
  ]


def ustvari_tabele(tabele):
  with tabele[0].conn:
    tabele[0].conn.execute("PRAGMA foreign_keys = ON;")
    for t in tabele:
      t.ustvari()


def izbrisi_tabele(tabele):
  with tabele[0].conn:
    tabele[0].conn.execute("PRAGMA foreign_keys = ON;")
    for t in reversed(tabele):
      t.izbrisi()


def izprazni_tabele(tabele):
  with tabele[0].conn:
    tabele[0].conn.execute("PRAGMA foreign_keys = ON;")
    for t in reversed(tabele):
      t.izprazni()


def uvozi_podatke(tabele, encoding="UTF-8"):
  with tabele[0].conn:
    tabele[0].conn.execute("PRAGMA foreign_keys = ON;")
    for t in tabele:
      t.uvozi(encoding=encoding)


def ustvari_bazo(conn):
  tabele = pripravi_tabele(conn)
  izbrisi_tabele(tabele)
  ustvari_tabele(tabele)
  uvozi_podatke(tabele)


if __name__ == "__main__":
  conn = ustvari_povezavo()
  try:
    tabele = pripravi_tabele(conn)
    izbrisi_tabele(tabele)
    ustvari_tabele(tabele)
    print("Tabele so uspešno ustvarjene prek razredov v baza.py.")
  finally:
    conn.close()