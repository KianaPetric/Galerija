from pathlib import Path
import re
import pandas as pd


def izvleci_leto(val):
    if pd.isna(val):
        return None
    m = re.search(r"\b(1[4-9]\d{2}|20\d{2})\b", str(val))
    return int(m.group(1)) if m else None


def doloci_obdobje(leto) -> str:
    if leto is None:
        return "Neznano"
    if leto < 1600:
        return "Renesansa in zgodnji novi vek"
    if leto < 1750:
        return "Barok in rokoko"
    if leto < 1850:
        return "Klasicizem in romantika"
    if leto < 1900:
        return "Realizem in impresionizem"
    if leto < 1945:
        return "Moderna (1900–1945)"
    if leto < 1970:
        return "Povojna umetnost in pop art"
    return "Sodobna umetnost (1970+)"


baza_mape = Path(__file__).resolve().parent
vhodni_csv = baza_mape / "podatki" / "umetnina_s_fk.csv"
vhodni_xlsx = baza_mape / "podatki" / "podatki_neurejeni.xlsx"

if vhodni_csv.exists():
    df = pd.read_csv(vhodni_csv, encoding="utf-8-sig")
else:
    df = pd.read_excel(vhodni_xlsx, sheet_name="umetnina", engine="openpyxl")

mozni_stolpci_zbirke = ["zbirka", "naziv_zbirke", "oddelek", "collection"]
stolpec_zbirke = next((c for c in mozni_stolpci_zbirke if c in df.columns), None)
if stolpec_zbirke is None:
    raise KeyError(f"Stolpca za zbirko nisem našel. Na voljo so: {list(df.columns)}")

mozni_stolpci_leta = ["leto_zacetka", "leto", "datum", "date", "year"]
stolpec_leta = next((c for c in mozni_stolpci_leta if c in df.columns), None)

df["_zbirka_cista"] = df[stolpec_zbirke].map(
    lambda v: "Neznano" if pd.isna(v) or not str(v).strip() else str(v).strip()
)
df["_leto"] = df[stolpec_leta].map(izvleci_leto) if stolpec_leta else None

unikatne_zbirke = sorted(df["_zbirka_cista"].unique())
zbirka_v_id = {naziv: idx for idx, naziv in enumerate(unikatne_zbirke, start=1)}

vrstice_zbirka = []
for naziv, idx in zbirka_v_id.items():
    leta_v_skupini = df.loc[df["_zbirka_cista"] == naziv, "_leto"].dropna()
    mediana_leta = int(leta_v_skupini.median()) if not leta_v_skupini.empty else None
    vrstice_zbirka.append({
        "id_zbirke": idx,
        "naziv": naziv,
        "obdobje": doloci_obdobje(mediana_leta),
    })

zbirka_df = pd.DataFrame(vrstice_zbirka)
zbirka_df.to_csv(baza_mape / "podatki" / "zbirka.csv", index=False, encoding="utf-8-sig")

for col in ("id_zbirke", "id_obdobja"):
    if col in df.columns:
        df = df.drop(columns=[col])

df["id_zbirke"] = df["_zbirka_cista"].map(zbirka_v_id)
df.drop(columns=["_zbirka_cista", "_leto"]).to_csv(
    vhodni_csv, index=False, encoding="utf-8-sig"
)

print(f"Generiranih zbirk: {len(zbirka_df)}")
print("Praznih id_zbirke v umetnina_s_fk:", df["id_zbirke"].isna().sum())