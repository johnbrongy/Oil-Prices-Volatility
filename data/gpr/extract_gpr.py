import os
import requests

OUT = "/content/drive/MyDrive/oil-volatility-project/data/raw/gpr"
URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"

def main():
    os.makedirs(OUT, exist_ok=True)

    r = requests.get(URL, timeout=60)
    if r.status_code != 200:
        print("failed, run again")
        return

    with open(os.path.join(OUT, "gpr_daily.xls"), "wb") as f:
        f.write(r.content)
    print("saved gpr_daily.xls")

if __name__ == "__main__":
    main()
