from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import sqlite3 as dbapi
from typing import Iterable, Iterator, Optional

BAZA = "galerija.db"


def ustvari_povezavo(pot_do_baze: str = BAZA) -> dbapi.Connection:
    """Odpre SQLite povezavo z vklopljeno podporo za tuje ključe."""
    conn = dbapi.connect(pot_do_baze)
    conn.row_factory = dbapi.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


class Entiteta:
    """Osnovni razred za poizvedovanje in brisanje nad tabelo v bazi."""

    tabela: str = ""
    pk: str = "id"
    razred: type = object

    def __init__(self, conn: dbapi.Connection) -> None:
        self.conn = conn

    @classmethod
    def iz_vrstice(cls, vrstica: dbapi.Row):
        """Pretvori vrstico iz baze v objekt modela."""
        return cls.razred(**dict(vrstica))

    def iter_vse(self, limit: Optional[int] = None) -> Iterator:
        """Iterira po vrsticah brez nalaganja vsega v pomnilnik naenkrat."""
        sql = f"SELECT * FROM {self.tabela} ORDER BY {self.pk}"
        params: tuple = ()
        if limit is not None:
            sql += " LIMIT ?"
            params = (limit,)
        cur = self.conn.execute(sql, params)
        for vrstica in cur:
            yield self.iz_vrstice(vrstica)

    def poisci_vse(self, limit: Optional[int] = None) -> list:
        """Vrne seznam objektov za vse (ali omejeno število) vrstic."""
        return list(self.iter_vse(limit=limit))

    def poisci_po_id(self, identiteta: int):
        """Vrne objekt glede na primarni ključ ali None."""
        sql = f"SELECT * FROM {self.tabela} WHERE {self.pk} = ?"
        vrstica = self.conn.execute(sql, (identiteta,)).fetchone()
        return self.iz_vrstice(vrstica) if vrstica else None

    def izbrisi(self, identiteta: int) -> int:
        """Izbriše zapis glede na primarni ključ in vrne število vrstic."""
        sql = f"DELETE FROM {self.tabela} WHERE {self.pk} = ?"
        with self.conn:
            cur = self.conn.execute(sql, (identiteta,))
        return cur.rowcount


@dataclass
class Umetnik:
    id_umetnika: Optional[int]
    ime: str
    priimek: Optional[str] = None
    leto_rojstva: Optional[int] = None
    leto_smrti: Optional[int] = None
    drzavljanstvo: Optional[str] = None


class UmetnikRepo(Entiteta):
    tabela = "umetnik"
    pk = "id_umetnika"
    razred = Umetnik


@dataclass
class Tehnika:
    id_tehnike: Optional[int]
    kategorija: str
    marin: Optional[str] = None


class TehnikaRepo(Entiteta):
    tabela = "tehnika"
    pk = "id_tehnike"
    razred = Tehnika


@dataclass
class Kustos:
    id_kustosa: Optional[int]
    ime: Optional[str] = None
    priimek: Optional[str] = None
    e_posta: Optional[str] = None


class KustosRepo(Entiteta):
    tabela = "kustos"
    pk = "id_kustosa"
    razred = Kustos


@dataclass
class Zbirka:
    id_zbirke: Optional[int]
    ime: str
    opis: Optional[str] = None
    obdobje: Optional[str] = None
    id_kustosa: Optional[int] = None


class ZbirkaRepo(Entiteta):
    tabela = "zbirka"
    pk = "id_zbirke"
    razred = Zbirka


@dataclass
class Razstava:
    id_razstave: Optional[int]
    naslov: str
    datum_zacetka: str
    datum_konca: Optional[str] = None
    lokacija_dvorana: Optional[str] = None
    id_kustosa: Optional[int] = None


class RazstavaRepo(Entiteta):
    tabela = "razstava"
    pk = "id_razstave"
    razred = Razstava


@dataclass
class Umetnina:
    sifra_id: Optional[int]
    naslov: str
    opis: Optional[str] = None
    kraj: Optional[str] = None
    leto_zacetka: Optional[int] = None
    leto_konca: Optional[int] = None
    id_umetnika: Optional[int] = None
    id_tehnike: Optional[int] = None
    id_zbirke: Optional[int] = None
    id_razstave: Optional[int] = None


class UmetninaRepo(Entiteta):
    tabela = "umetnina"
    pk = "sifra_id"
    razred = Umetnina

    def poisci_po_naslovu(self, iskalni_niz: str, limit: int = 30) -> list[Umetnina]:
        """Poišče umetnine po delnem ujemanju naslova."""
        vzorec = f"%{iskalni_niz.strip()}%"
        sql = """
            SELECT * FROM umetnina
            WHERE naslov LIKE ?
            ORDER BY naslov, sifra_id
            LIMIT ?
        """
        vrstice = self.conn.execute(sql, (vzorec, limit)).fetchall()
        return [self.iz_vrstice(r) for r in vrstice]

    def razstave_za_seznam(self, sifre: Iterable[int]) -> list[dict]:
        """Vrne povezave umetnin z razstavami in dvoranami za podane šifre."""
        sifre_seznam = [int(s) for s in sifre]
        if not sifre_seznam:
            return []
        ohranjeni = ",".join("?" for _ in sifre_seznam)
        sql = f"""
            SELECT
                u.sifra_id,
                u.naslov AS naslov_umetnine,
                r.id_razstave,
                r.naslov AS naslov_razstave,
                r.lokacija_dvorana,
                r.datum_zacetka,
                r.datum_konca
            FROM umetnina u
            LEFT JOIN umetnina_razstava ur ON ur.id_umetnine = u.sifra_id
            LEFT JOIN razstava r ON r.id_razstave = COALESCE(ur.id_razstave, u.id_razstave)
            WHERE u.sifra_id IN ({ohranjeni})
            ORDER BY COALESCE(r.lokacija_dvorana, 'Brez dvorane'), r.datum_zacetka, u.naslov
        """
        return [dict(r) for r in self.conn.execute(sql, sifre_seznam).fetchall()]


@dataclass
class PodatekORestavraciji:
    id_posega: Optional[int]
    datum: str
    sifra_id_umetnine: int
    opis_posega: Optional[str] = None
    restavrator: Optional[str] = None
    id_kustosa: Optional[int] = None


class PodatekORestavracijiRepo(Entiteta):
    tabela = "podatki_o_restavraciji"
    pk = "id_posega"
    razred = PodatekORestavraciji

    def najstarejsi_ali_brez_posega(self, limit: int = 20) -> list[dict]:
        """Vrne umetnine z najstarejšim posegom ali brez zapisa o restavraciji."""
        sql = """
            SELECT
                u.sifra_id,
                u.naslov,
                z.ime AS zbirka,
                MAX(p.datum) AS zadnji_poseg,
                COUNT(p.id_posega) AS st_posegov
            FROM umetnina u
            LEFT JOIN zbirka z ON z.id_zbirke = u.id_zbirke
            LEFT JOIN podatki_o_restavraciji p ON p.sifra_id_umetnine = u.sifra_id
            GROUP BY u.sifra_id, u.naslov, z.ime
            ORDER BY (zadnji_poseg IS NOT NULL), zadnji_poseg ASC, u.sifra_id ASC
            LIMIT ?
        """
        return [dict(r) for r in self.conn.execute(sql, (limit,)).fetchall()]


@dataclass
class UmetninaRazstava:
    id_umetnine: int
    id_razstave: int


class GalerijaModel:
    """Fasada modela, ki združuje repozitorije in domenske poizvedbe."""

    def __init__(self, pot_do_baze: str = BAZA) -> None:
        self.conn = ustvari_povezavo(pot_do_baze)
        self.umetniki = UmetnikRepo(self.conn)
        self.tehnike = TehnikaRepo(self.conn)
        self.kustosi = KustosRepo(self.conn)
        self.zbirke = ZbirkaRepo(self.conn)
        self.razstave = RazstavaRepo(self.conn)
        self.umetnine = UmetninaRepo(self.conn)
        self.restavracije = PodatekORestavracijiRepo(self.conn)

    def zapri(self) -> None:
        """Zapre povezavo do baze."""
        self.conn.close()

    def __enter__(self) -> "GalerijaModel":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.zapri()

    def povzetek_nacrta_obiska(self, sifre: list[int]) -> dict:
        """Izračuna število različnih razstav in opozorila za seznam ogleda."""
        vrstice = self.umetnine.razstave_za_seznam(sifre)
        razstave_id = {v["id_razstave"] for v in vrstice if v["id_razstave"] is not None}
        brez_razstave = [
            v["sifra_id"]
            for v in vrstice
            if v["id_razstave"] is None
        ]
        return {
            "st_umetnin": len(set(sifre)),
            "st_razlicnih_razstav": len(razstave_id),
            "brez_razstave": sorted(set(brez_razstave)),
        }

    def razporeditev_po_razstavah_in_dvoranah(self, sifre: list[int]) -> dict:
        """Združi izbrane umetnine po razstavah in dvoranah."""
        vrstice = self.umetnine.razstave_za_seznam(sifre)
        skupine: dict[tuple, list[str]] = defaultdict(list)
        for v in vrstice:
            kljuc = (
                v["lokacija_dvorana"] or "Brez dvorane",
                v["naslov_razstave"] or "Ni dodeljene razstave",
                v["datum_zacetka"] or "-",
            )
            oznaka = f"[{v['sifra_id']}] {v['naslov_umetnine']}"
            if oznaka not in skupine[kljuc]:
                skupine[kljuc].append(oznaka)
        return dict(skupine)

    def pregled_obsega_in_stanja(self) -> dict:
        """Vrne zbirni pregled obsega in manjkajočih metapodatkov za zaposlene."""
        skupaj = self.conn.execute("SELECT COUNT(*) FROM umetnina").fetchone()[0]
        brez_zbirke = self.conn.execute(
            "SELECT COUNT(*) FROM umetnina WHERE id_zbirke IS NULL"
        ).fetchone()[0]
        brez_letnice = self.conn.execute(
            "SELECT COUNT(*) FROM umetnina WHERE leto_zacetka IS NULL"
        ).fetchone()[0]
        brez_razstave = self.conn.execute(
            """
            SELECT COUNT(*) FROM umetnina u
            WHERE u.id_razstave IS NULL
              AND NOT EXISTS (
                  SELECT 1 FROM umetnina_razstava ur WHERE ur.id_umetnine = u.sifra_id
              )
            """
        ).fetchone()[0]
        null_priimki = self.conn.execute(
            "SELECT COUNT(*) FROM umetnik WHERE priimek IS NULL"
        ).fetchone()[0]
        po_zbirkah = self.conn.execute(
            """
            SELECT z.ime, COUNT(u.sifra_id) AS st
            FROM zbirka z
            LEFT JOIN umetnina u ON u.id_zbirke = z.id_zbirke
            GROUP BY z.id_zbirke, z.ime
            ORDER BY st DESC, z.ime
            """
        ).fetchall()
        return {
            "skupaj_umetnin": skupaj,
            "brez_zbirke": brez_zbirke,
            "brez_letnice": brez_letnice,
            "brez_razstave": brez_razstave,
            "umetniki_null_priimek": null_priimki,
            "po_zbirkah": [(r["ime"], r["st"]) for r in po_zbirkah],
        }