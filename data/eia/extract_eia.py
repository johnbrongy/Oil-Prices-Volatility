import os
import requests

OUT = "/content/drive/MyDrive/oil-volatility-project/data/raw/eia"
URL = "https://www.eia.gov/dnav/pet/hist_xls/WCESTUS1w.xls"

def main():
    os.makedirs(OUT, exist_ok=True)

    r = requests.get(URL, timeout=60)
    if r.status_code != 200:
        print("failed, run again")
        return

    with open(os.path.join(OUT, "crude_inventories.xls"), "wb") as f:
        f.write(r.content)
    print("saved crude_inventories.xls")

if __name__ == "__main__":
    main()
