from pathlib import Path
import random
import pandas as pd

random.seed(42)

baza_mape = Path(__file__).resolve().parent
podatki_dir = baza_mape / "podatki"
podatki_dir.mkdir(parents=True, exist_ok=True)

umetnina_csv = podatki_dir / "umetnina_s_fk.csv"
kustos_csv = podatki_dir / "kustos.csv"

if not umetnina_csv.exists():
    raise FileNotFoundError(f"Manjka datoteka: {umetnina_csv}")

df_umetnina = pd.read_csv(umetnina_csv, encoding="utf-8-sig")
id_col = next(
    (c for c in ["sifra_id", "id_umetnine", "id", "ID"] if c in df_umetnina.columns),
    df_umetnina.columns[0],
)
vsi_id_umetnin = (
    df_umetnina[id_col]
    .dropna()
    .astype(str)
    .str.strip()
    .loc[lambda s: s != ""]
    .unique()
    .tolist()
)

if not vsi_id_umetnin:
    raise ValueError(f"V stolpcu '{id_col}' ni veljavnih ID-jev umetnin.")

if kustos_csv.exists():
    df_kustos = pd.read_csv(kustos_csv, encoding="utf-8-sig")
    k_col = "id_kustos" if "id_kustos" in df_kustos.columns else df_kustos.columns[0]
    id_kustosov = df_kustos[k_col].dropna().tolist()
else:
    id_kustosov = list(range(1, 9))

if not id_kustosov:
    id_kustosov = [1]

razstave = [
    (1, "Od renesanse do moderne", "Velika dvorana", "2024-03-01", "2024-06-30"),
    (2, "Svetloba in barva", "Galerija zahod", "2024-09-15", "2025-01-15"),
    (3, "Grafični odtis skozi stoletja", "Kabinet grafike", "2025-02-10", "2025-05-25"),
    (4, "Oblike v prostoru", "Atrij", "2025-06-01", "2025-10-12"),
    (5, "Sodobni pogledi", "Dvorana B", "2026-01-20", "2026-05-31"),
    (6, "Izbor iz depoja", "Osrednja dvorana", "2026-07-01", "2026-11-30"),
]

razstava_df = pd.DataFrame(
    [
        {
            "id_razstave": rid,
            "naslov": naslov,
            "lokacija_dvorana": lokacija,
            "datum_zacetka": zac,
            "datum_konca": kon,
            "id_kustos": id_kustosov[idx % len(id_kustosov)],
        }
        for idx, (rid, naslov, lokacija, zac, kon) in enumerate(razstave)
    ]
)
razstava_izhod = podatki_dir / "razstava.csv"
razstava_df.to_csv(razstava_izhod, index=False, encoding="utf-8-sig")

# Sintetične povezave umetnina <-> razstava (brez podvajanja)
povezave = []
for rid, *_ in razstave:
    k = min(120, len(vsi_id_umetnin))
    for sifra in random.sample(vsi_id_umetnin, k=k):
        povezave.append({"id_umetnine": sifra, "id_razstave": rid})

povezave_df = pd.DataFrame(povezave).drop_duplicates()
povezave_izhod = podatki_dir / "umetnina_razstava.csv"
povezave_df.to_csv(povezave_izhod, index=False, encoding="utf-8-sig")

print(f"Uporabljen ID umetnine: {id_col}")
print(f"Generiranih razstav: {len(razstava_df)} -> {razstava_izhod}")
print(f"Generiranih povezav: {len(povezave_df)} -> {povezave_izhod}")