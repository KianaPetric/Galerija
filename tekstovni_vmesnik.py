from __future__ import annotations

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")

from model import GalerijaModel


def _preberi_int(poziv: str, dovoli_prazno: bool = False) -> Optional[int]:
    """Prebere celo število iz standardnega vhoda."""
    while True:
        surovo = input(poziv).strip()
        if dovoli_prazno and surovo == "":
            return None
        try:
            return int(surovo)
        except ValueError:
            print("Vnesi veljavno celo število.")


def iskanje_po_naslovu(model: GalerijaModel, seznam_ogleda: list[int]) -> None:
    """1. Iskanje umetnin po delnem ujemanju naslova."""
    niz = input("Del naslova: ").strip()
    zadetki = model.umetnine.poisci_po_naslovu(niz)
    if not zadetki:
        print("Ni zadetkov.")
        return
    for u in zadetki:
        print(f"[{u.sifra_id}] {u.naslov} ({u.leto_zacetka or '?'})")
    sifra = _preberi_int(
        "Dodaj šifro na seznam ogleda (Enter za preskok): ",
        dovoli_prazno=True,
    )
    if sifra is not None and model.umetnine.poisci_po_id(sifra) is not None:
        if sifra not in seznam_ogleda:
            seznam_ogleda.append(sifra)
            print(f"Dodano ({sifra}).")
        else:
            print("Umetnina je že na seznamu.")


def nacrtovalec_obiska(model: GalerijaModel, seznam_ogleda: list[int]) -> None:
    """2. Načrtovalec obiska: upravljanje seznama in izračun različnih razstav."""
    while True:
        print(f"\nTrenutni seznam ogleda ({len(seznam_ogleda)}): {seznam_ogleda}")
        print("a - dodaj šifro, o - odstrani šifro, p - izračun razstav, t - nazaj")
        ukaz = input("Ukaz: ").strip().lower()
        if ukaz == "t":
            break
        if ukaz == "a":
            sifra = _preberi_int("Šifra ID umetnine: ")
            if sifra is not None and model.umetnine.poisci_po_id(sifra):
                if sifra not in seznam_ogleda:
                    seznam_ogleda.append(sifra)
                print("Posodobljeno.")
            else:
                print("Umetnina ne obstaja.")
        elif ukaz == "o":
            sifra = _preberi_int("Šifra ID za odstranitev: ")
            if sifra in seznam_ogleda:
                seznam_ogleda.remove(sifra)
                print("Odstranjeno.")
            else:
                print("Šifre ni na seznamu.")
        elif ukaz == "p":
            povzetek = model.povzetek_nacrta_obiska(seznam_ogleda)
            print(
                f"Izbranih umetnin: {povzetek['st_umetnin']} | "
                f"Različnih razstav: {povzetek['st_razlicnih_razstav']}"
            )
            if povzetek["brez_razstave"]:
                print(f"Brez razstave: {povzetek['brez_razstave']}")


def razporeditev_po_dvoranah(
    model: GalerijaModel,
    seznam_ogleda: list[int],
) -> None:
    """3. Razporeditev izbranih umetnin po razstavah in dvoranah."""
    if not seznam_ogleda:
        print("Seznam za ogled je prazen.")
        return
    skupine = model.razporeditev_po_razstavah_in_dvoranah(seznam_ogleda)
    for (dvorana, razstava, datum), dela in skupine.items():
        print(f"\nDvorana: {dvorana} | Razstava: {razstava} (od {datum})")
        for d in dela:
            print(f"  - {d}")


def pregled_restavracij(model: GalerijaModel) -> None:
    """4. Pregled za zaposlene: kdaj je treba pogledati restavracijo."""
    limit = _preberi_int("Koliko zapisov naj izpišem (privzeto 15): ", dovoli_prazno=True)
    vrstice = model.restavracije.najstarejsi_ali_brez_posega(limit=limit or 15)
    print("\nUmetnine za restavratorski pregled (najprej brez posega / najstarejše):")
    for r in vrstice:
        print(
            f"[{r['sifra_id']}] {r['naslov']} | Zbirka: {r['zbirka'] or '-'} | "
            f"Zadnji poseg: {r['zadnji_poseg'] or 'NIKOLI'} (posegov: {r['st_posegov']})"
        )


def pregled_obsega_in_stanja(model: GalerijaModel) -> None:
    """5. Hiter pregled obsega in stanja umetnin za zaposlene."""
    p = model.pregled_obsega_in_stanja()
    print("\n--- STANJE BAZE ---")
    print(f"Skupaj umetnin:              {p['skupaj_umetnin']}")
    print(f"Brez zbirke:                 {p['brez_zbirke']}")
    print(f"Brez letnice začetka:         {p['brez_letnice']}")
    print(f"Brez razstave:               {p['brez_razstave']}")
    print(f"Umetniki z NULL priimkom:    {p['umetniki_null_priimek']}")
    print("Po zbirkah:")
    for ime, st in p["po_zbirkah"]:
        print(f"  - {ime}: {st}")


def meni() -> None:
    """Glavna zanka tekstovnega vmesnika."""
    seznam_ogleda: list[int] = []
    with GalerijaModel() as model:
        while True:
            print("\n=== GALERIJA (CLI - MVC) ===")
            print("1. Iskanje umetnin po naslovu")
            print("2. Načrtovalec obiska (seznam in število razstav)")
            print("3. Razporeditev izbranih umetnin po razstavah in dvoranah")
            print("4. Pregled za zaposlene: restavratorski pregled")
            print("5. Pregled za zaposlene: obseg in stanje umetnin")
            print("0. Izhod")
            izbira = input("Izbira: ").strip()
            if izbira == "0":
                break
            if izbira == "1":
                iskanje_po_naslovu(model, seznam_ogleda)
            elif izbira == "2":
                nacrtovalec_obiska(model, seznam_ogleda)
            elif izbira == "3":
                razporeditev_po_dvoranah(model, seznam_ogleda)
            elif izbira == "4":
                pregled_restavracij(model)
            elif izbira == "5":
                pregled_obsega_in_stanja(model)
            else:
                print("Neveljavna izbira.")


if __name__ == "__main__":
    meni()