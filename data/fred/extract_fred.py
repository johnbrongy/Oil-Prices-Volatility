import os
import requests

OUT = "/content/drive/MyDrive/oil-volatility-project/data/raw/fred"

SERIES = {
    "brent": "DCOILBRENTEU",
    "wti": "DCOILWTICO",
    "ovx": "OVXCLS",
    "dollar_index": "DTWEXBGS",
}

def main():
    os.makedirs(OUT, exist_ok=True)

    for name, series_id in SERIES.items():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
        r = requests.get(url, timeout=60)
        if r.status_code != 200:
            print(name, "failed, run again")
            continue

        with open(os.path.join(OUT, f"{name}.csv"), "wb") as f:
            f.write(r.content)
        print(name, "saved,", len(r.text.splitlines()) - 1, "rows")

if __name__ == "__main__":
    main()
