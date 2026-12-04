import gzip
from pathlib import Path

import httpx
import polars as pl

BULK_URL = "https://api.scryfall.com/bulk-data"
HEADERS = {
    "User-Agent": "MTG-Meta-Intelligence/1.1", 
    "Accept": "application/json"
}
DATA_DIR = Path(__file__).resolve().parents[3] / "data"
NON_CARD_LAYOUTS = [
    "art_series", 
    "front_card", 
    "token", 
    "double_faced_token", 
    "emblem", 
    "planar", 
    "scheme", 
    "vanguard"
]
COLUMNS = [
    "oracle_id", 
    "name", 
    "layout", 
    "mana_cost", 
    "cmc", 
    "type_line", 
    "oracle_text", 
    "colors", 
    "color_identity", 
    "keywords", 
    "power", 
    "toughness", 
    "rarity", 
    "set", 
    "image_url", 
    "scryfall_uri"
]

def get_oracle_bulk_info() -> dict: 
    """ Ask Scryfall which oracle_cards file is current. Return its download_uri and updated_at."""
    r = httpx.get(BULK_URL, headers=HEADERS, timeout=30)
    
    body = r.json()
    for item in body["data"]:
        if item["type"] == "oracle_cards":
            return {
                "updated_at": item["updated_at"], 
                "download_uri": item["jsonl_download_uri"]
            }
    raise RuntimeError("oracle_cards not found!")


def download(url: str, dest: Path) -> Path:
    """Stream the file to dest. Skip if dest already exists."""
    if dest.exists():
        return dest 

    dest.parent.mkdir(parents=True, exist_ok=True)

    tmp = dest.with_name(dest.name + ".part")
    
    with httpx.stream("GET", url, headers=HEADERS, timeout=60, follow_redirects=True) as r: 
        r.raise_for_status()
        with open(tmp, "wb") as f: 
            f.writelines(r.iter_bytes())

    tmp.replace(dest)
    return dest 

def to_parquet(raw_path: Path, out: Path) -> None:
    """ Load with polars, keep the columns we need, write parquet"""
    with gzip.open(raw_path, "rb") as f: 
        df = pl.read_ndjson(f, infer_schema_length=None)
        df = df.filter(~pl.col("layout").is_in(NON_CARD_LAYOUTS))

        faces_text = (
            pl.col("card_faces")
            .list.eval(pl.element().struct.field("oracle_text"))
            .list.join("\n//\n")
        )

        front_cost = pl.col("card_faces").list.first().struct.field("mana_cost")
        df = df.with_columns(
            pl.coalesce("oracle_text", faces_text).alias("oracle_text"),
            pl.coalesce("mana_cost", front_cost).alias("mana_cost"),
            pl.coalesce(pl.col("image_uris").struct.field("normal"),
                        pl.col("card_faces").list.first().struct.field("image_uris").struct.field("normal"),
                        ).alias("image_url")
        )

        df = df.select(COLUMNS)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(out)

    
def main() -> None: 
    """Run all three steps in order"""
    download_data = get_oracle_bulk_info()

    
    date = download_data["download_uri"].split("/")[4].split(".")[0].split("-")[2]
    dest = DATA_DIR / "raw" / "scryfall" / f"oracle_cards_{date}.jsonl.gz"
    
    download_path = download(download_data["download_uri"], dest)
    to_parquet(download_path, DATA_DIR / "parquet" / "cards.parquet")

if __name__ == "__main__":
    main() 