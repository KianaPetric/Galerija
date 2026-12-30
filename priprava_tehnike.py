from pathlib import Path
import pandas as pd


def zdruzi_tehniko_loceno(val) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Neznano"
    t = str(val).lower().strip()
    if t == "neznano":
        return "Neznano"

    # Fotografija (ločeno od grafičnih odtisov)
    if any(
        k in t
        for k in (
            "gelatin silver",
            "chromogenic",
            "albumen",
            "platinum",
            "palladium",
            "dye imbibition",
            "cyanotype",
            "daguerreotype",
            "photomontage",
            "photogravure",
            "photograph",
            "polaroid",
            "ambrotype",
            "tintype",
        )
    ):
        return "Fotografija"

    # Lesorez in linorez
    if "woodblock" in t or "woodcut" in t:
        return "Lesorez"
    if "linocut" in t:
        return "Linorez"

    # Litografija in sorodne tehnike
    if "lithograph" in t or "lithotint" in t or "zincograph" in t:
        return "Litografija"

    # Grafične tehnike (ločene)
    if "etching" in t:
        return "Jedkanica"
    if "drypoint" in t:
        return "Suha igla"
    if "aquatint" in t:
        return "Akvatinta"
    if "engraving" in t or "mezzotint" in t:
        return "Bakrorez / gravura"
    if any(k in t for k in ("screenprint", "silkscreen", "serigraph")):
        return "Sitotisk"
    if "monotype" in t or "monoprint" in t:
        return "Monotipija"
    if "stencil" in t or "letterpress" in t:
        return "Šablonski tisk"
    if "print" in t:
        return "Grafični odtis (splošno)"

    # Slikarske tehnike (ločene)
    if "oil" in t:
        return "Oljna slika"
    if "acrylic" in t:
        return "Akril"
    if "watercolor" in t:
        return "Akvarel"
    if "gouache" in t:
        return "Gvaš"
    if "tempera" in t:
        return "Tempera"
    if "pastel" in t:
        return "Pastel"
    if "encaustic" in t:
        return "Enkaustika"
    if "enamel" in t:
        return "Emajl"

    # Risba
    if any(
        k in t
        for k in (
            "drawing",
            "ink",
            "charcoal",
            "graphite",
            "pencil",
            "chalk",
            "crayon",
            "marker",
            "metalpoint",
        )
    ):
        return "Risba"

    # Kiparstvo in materiali (ločeno)
    if "bronze" in t:
        return "Bron (kiparstvo)"
    if "marble" in t:
        return "Marmor (kiparstvo)"
    if any(k in t for k in ("ceramic", "terracotta", "terra-cotta", "earthenware", "porcelain", "pottery")):
        return "Keramika / terakota"
    if any(
        k in t
        for k in (
            "sculpture",
            "stone",
            "plaster",
            "iron",
            "steel",
            "aluminum",
            "glass",
            "silver",
            "gold",
            "copper",
            "lead",
            "wax",
        )
    ):
        return "Kiparstvo / objekt"
    if "wood" in t or "oak" in t:
        return "Les / leseni objekt"

    # Tekstil
    if any(k in t for k in ("textile", "weaving", "tapestry", "cotton", "silk", "wool", "fiber", "cloth")):
        return "Tekstil"

    # Mešani medij / kolaž
    if any(k in t for k in ("mixed media", "collage", "assemblage", "box construction", "miniature room")):
        return "Mešani medij / kolaž"

    return "Drugo"


baza_mape = Path(__file__).resolve().parent
vhodni_csv = baza_mape / "podatki" / "umetnina_s_fk.csv"
vhodni_xlsx = baza_mape / "podatki" / "podatki_neurejeni.xlsx"

if vhodni_csv.exists():
    df = pd.read_csv(vhodni_csv, encoding="utf-8-sig")
else:
    df = pd.read_excel(vhodni_xlsx, sheet_name="umetnina", engine="openpyxl")

# Če je bil id_tehnike že prej pripet, ga pred ponovnim mapiranjem odstranimo
if "id_tehnike" in df.columns:
    df = df.drop(columns=["id_tehnike"])

df["tehnika_zdruzena"] = df["medij"].map(zdruzi_tehniko_loceno)

unikatne_tehnike = sorted(df["tehnika_zdruzena"].unique())
tehnika_v_id = {naziv: idx for idx, naziv in enumerate(unikatne_tehnike, start=1)}

tehnika_df = pd.DataFrame(
    [{"id_tehnike": idx, "naziv": naziv} for naziv, idx in tehnika_v_id.items()]
)
tehnika_df.to_csv(baza_mape / "podatki" / "tehnika.csv", index=False, encoding="utf-8-sig")

df["id_tehnike"] = df["tehnika_zdruzena"].map(tehnika_v_id)
df.drop(columns=["tehnika_zdruzena"]).to_csv(
    baza_mape / "podatki" / "umetnina_s_fk.csv",
    index=False,
    encoding="utf-8-sig",
)

print(f"Generiranih tehnik: {len(tehnika_df)}")
print("Praznih id_tehnike v umetnina_s_fk:", df["id_tehnike"].isna().sum())
print("ID za 'Neznano':", tehnika_v_id["Neznano"])