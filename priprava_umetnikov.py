from pathlib import Path
from collections import Counter
import random
import pandas as pd

vhodni_xlsx = Path(__file__).resolve().parent / "podatki" / "podatki_neurejeni.xlsx"
df = pd.read_excel(vhodni_xlsx, sheet_name="umetnina")

# 1. Preslikava mest/regij/variacij v državo (po potrebi dopolni)
kraj_v_drzavo = {
    "United States": "United States",
    "New York": "United States",
    "New York City": "United States",
    "Chicago": "United States",
    "Philadelphia": "United States",
    "France": "France",
    "Paris": "France",
    "Saint-Rémy-de-Provence": "France",
    "England": "United Kingdom",
    "Scotland": "United Kingdom",
    "London": "United Kingdom",
    "United Kingdom": "United Kingdom",
    "Japan": "Japan",
    "Germany": "Germany",
    "Spain": "Spain",
    "Italy": "Italy",
    "Mexico": "Mexico",
    "Netherlands": "Netherlands",
    "Belgium": "Belgium",
    "Norway": "Norway",
    "Switzerland": "Switzerland",
    "China": "China",
    "Nigeria": "Nigeria",
    "Russia": "Russia",
    "Austria": "Austria",
    "Democratic Republic of the Congo": "Democratic Republic of the Congo",
    "Czech Republic": "Czech Republic",
    "Romania": "Romania",
    "South Africa": "South Africa",
    "Ghana": "Ghana",
    "India": "India",
}

# 2. Približna preslikava države v državljanstvo (za umetno dopolnitev)
drzava_v_drzavljanstvo = {
    "United States": "American",
    "France": "French",
    "United Kingdom": "British",
    "Japan": "Japanese",
    "Germany": "German",
    "Spain": "Spanish",
    "Italy": "Italian",
    "Mexico": "Mexican",
    "Netherlands": "Dutch",
    "Belgium": "Belgian",
    "Norway": "Norwegian",
    "Switzerland": "Swiss",
    "China": "Chinese",
    "Nigeria": "Nigerian",
    "Russia": "Russian",
    "Austria": "Austrian",
    "Democratic Republic of the Congo": "Congolese",
    "Czech Republic": "Czech",
    "Romania": "Romanian",
    "South Africa": "South African",
    "Ghana": "Ghanaian",
    "India": "Indian",
}

df["leto_zacetka_num"] = pd.to_numeric(df["leto_zacetka"], errors="coerce")
df["drzava_dela"] = df["kraj"].astype(str).str.strip().map(kraj_v_drzavo)
df.loc[df["kraj"].isna(), "drzava_dela"] = None

# Rezervni nabor držav, če kraj ni v slovarju ali manjka
rezervne_drzave = list(drzava_v_drzavljanstvo.keys())
rng = random.Random(42)

vrstice_umetnik = []
umetnik_v_id = {}

for idx, (ime, skupina) in enumerate(df.dropna(subset=["umetnik"]).groupby("umetnik"), start=1):
    ime_cisto = str(ime).strip()
    umetnik_v_id[ime_cisto] = idx

    drzave_stevec = Counter(skupina["drzava_dela"].dropna())
    if drzave_stevec:
        drzava = drzave_stevec.most_common(1)[0][0]
    else:
        drzava = rng.choice(rezervne_drzave)

    drzavljanstvo = drzava_v_drzavljanstvo.get(drzava, drzava)

    min_leto = skupina["leto_zacetka_num"].min()
    if pd.notna(min_leto):
        leto_rojstva = int(min_leto) - rng.randint(25, 45)
    else:
        leto_rojstva = rng.randint(1850, 1970)

    vrstice_umetnik.append({
        "id_umetnika": idx,
        "ime": ime_cisto,
        "drzava_iz_kraja": drzava,
        "drzavljanstvo": drzavljanstvo,
        "leto_rojstva": leto_rojstva,
    })

umetnik_df = pd.DataFrame(vrstice_umetnik)
umetnik_df.to_csv("podatki/umetnik.csv", index=False, encoding="utf-8-sig")

# Po želji še preslikava id_umetnika nazaj na tabelo umetnina
df["id_umetnika"] = df["umetnik"].astype(str).str.strip().map(umetnik_v_id)
df.drop(columns=["leto_zacetka_num", "drzava_dela"]).to_csv(
    "podatki/umetnina_s_fk.csv", index=False, encoding="utf-8-sig"
)
print(f"Generiranih umetnikov: {len(umetnik_df)}")

import pandas as pd

umetnik = pd.read_csv("podatki/umetnik.csv", encoding="utf-8-sig")
umetnina = pd.read_csv("podatki/umetnina_s_fk.csv", encoding="utf-8-sig")

print("Umetniki:", len(umetnik))
print("Manjkajoči id_umetnika v umetnina_s_fk:", umetnina["id_umetnika"].isna().sum())
print("Razpon letnic rojstva:", umetnik["leto_rojstva"].min(), "–", umetnik["leto_rojstva"].max())
print("Top državljanstva:\n", umetnik["drzavljanstvo"].value_counts().head(10))
print("Podvojeni ID-ji umetnikov:", umetnik["id_umetnika"].duplicated().sum())