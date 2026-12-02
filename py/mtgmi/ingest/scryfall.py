from pathlib import Path

import httpx

BULK_URL = "https://api.scryfall.com/bulk-data"
HEADERS = {
    "User-Agent": "MTG-Meta-Intelligence/1.1", 
    "Accept": "application/json"
}
DATA_DIR = Path(__file__).resolve().parents[3] / "data"

def get_oracle_bulk_info() -> dict: 
    """ Ask Scryfall which oracle_cards file is current. Return its download_uri and updated_at."""
    r = httpx.get(BULK_URL, headers=HEADERS, timeout=30)
    
    body = r.json()
    for item in body["data"]:
        if item["type"] == "oracle_cards":
            # print(item)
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
    # tmp.replace(dest)
    
    with httpx.stream("GET", url, headers=HEADERS, timeout=60, follow_redirects=True) as r: 
        r.raise_for_status()
        with open(tmp, "wb") as f: 
            f.writelines(r.iter_bytes())

    tmp.replace(dest)
    return dest 

def to_parquet(raw_json: Path, out: Path) -> None:
    """ Load with polars, keep the columns we need, write parquet"""

def main() -> None: 
    """Run all three steps in order"""
    download_data = get_oracle_bulk_info()

    # print(download_data["download_uri"])

    date = download_data["download_uri"].split("/")[4].split(".")[0].split("-")[2]
    dest = DATA_DIR / "raw" / "scryfall" / f"oracle_cards_{date}.jsonl.gz"
    # print(dest)

    download_path = download(download_data["download_uri"], dest)
    print(download_path)

if __name__ == "__main__":
    main() 