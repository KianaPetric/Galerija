from pathlib import Path
import pandas as pd

baza_mape = Path(__file__).resolve().parent
podatki_dir = baza_mape / "podatki"
zbirka_csv = podatki_dir / "zbirka.csv"

kustosi = [
    ("dr. Maja Novak", "Sodobna umetnost", "maja.novak@galerija.si"),
    ("Luka Kovač", "Grafika in risba", "luka.kovac@galerija.si"),
    ("Ana Horvat", "Slikarstvo (stari mojstri)", "ana.horvat@galerija.si"),
    ("Matej Krajnc", "Fotografija in novi mediji", "matej.krajnc@galerija.si"),
    ("Nina Zupančič", "Kiparstvo in objekti", "nina.zupancic@galerija.si"),
    ("Tomaž Potočnik", "Tekstil in uporabna umetnost", "tomaz.potocnik@galerija.si"),
    ("Sara Vidmar", "Konzerviranje in razstave", "sara.vidmar@galerija.si"),
    ("Jan Mlakar", "Mednarodne zbirke", "jan.mlakar@galerija.si"),
]

# Če zbirka.csv že obstaja, lahko vsakemu kustosu dodelimo id_zbirke (ciklično)
id_zbirk = []
if zbirka_csv.exists():
    df_zbirka = pd.read_csv(zbirka_csv, encoding="utf-8-sig")
    z_col = "id_zbirke" if "id_zbirke" in df_zbirka.columns else df_zbirka.columns[0]
    id_zbirk = df_zbirka[z_col].dropna().tolist()

vrstice = []
for idx, (ime_priimek, kustva, email) in enumerate(kustosi, start=1):
    zapis = {
        "id_kustos": idx,
        "ime_priimek": ime_priimek,
        "kustva": kustva,
        "e_posta": email,
    }
    if id_zbirk:
        zapis["id_zbirke"] = id_zbirk[(idx - 1) % len(id_zbirk)]
    vrstice.append(zapis)

kustos_df = pd.DataFrame(vrstice)
izhodni_csv = podatki_dir / "kustos.csv"
kustos_df.to_csv(izhodni_csv, index=False, encoding="utf-8-sig")

print(f"Generiranih kustosov: {len(kustos_df)}")
print(f"Shranjeno v: {izhodni_csv}")