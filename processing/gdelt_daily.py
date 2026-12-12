import os
import requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor

START = "2015-02"
END = "2025-12"
OUT = "/content/drive/MyDrive/oil-volatility-project/data/processed/gdelt_daily"
TMP = "gdelt_tmp"
MASTER_LIST = "https://data.gdeltproject.org/gdeltv2/masterfilelist.txt"

COLUMN_NUMBERS = [7, 17, 29, 30, 31, 34, 59]
COLUMN_NAMES = [
    "actor1", "actor2", "quad_class",
    "goldstein", "mentions", "tone", "date_added",
]

FEATURES = [
    "events", "goldstein", "tone",
    "mentions", "conflict", "cooperation",
]

def download(url):
    path = os.path.join(TMP, url.split("/")[-1])

    for _ in range(3):
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 404:
                return True
            if r.status_code == 200:
                with open(path, "wb") as f:
                    f.write(r.content)
                return True
        except Exception:
            pass
    return False

def read_file(path):
    try:
        table = pd.read_csv(path, sep="\t", header=None, usecols=COLUMN_NUMBERS)
    except pd.errors.EmptyDataError:
        return None

    table.columns = COLUMN_NAMES
    table = table.dropna(subset=["actor1", "actor2"])
    return table

def read_month(folder):
    paths = []
    for filename in sorted(os.listdir(folder)):
        path = os.path.join(folder, filename)
        paths.append(path)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(read_file, paths))

    tables = []
    for table in results:
        if table is not None:
            tables.append(table)

    for path in paths:
        os.remove(path)

    monthly_data = pd.concat(tables, ignore_index=True)

    return monthly_data

def count_daily(table):
    date_text = table["date_added"].astype(str)
    date_text = date_text.str[:8]
    table["date"] = pd.to_datetime(date_text, format="%Y%m%d")

    table["events"] = 1
    table["conflict"] = 0
    table["cooperation"] = 0

    is_conflict = table["quad_class"] >= 3
    is_cooperation = table["quad_class"] <= 2

    table.loc[is_conflict, "conflict"] = 1
    table.loc[is_cooperation, "cooperation"] = 1

    daily = table.groupby(["date", "actor1", "actor2"])[FEATURES].sum()
    daily = daily.reset_index()

    return daily

def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)

    print("getting file list...")
    lines = requests.get(MASTER_LIST).text.splitlines()

    months = {}
    for line in lines:
        if not line.strip().endswith(".export.CSV.zip"):
            continue
        url = line.split()[-1].replace("http://", "https://")
        name = url.split("/")[-1]
        month = name[:4] + "-" + name[4:6]
        if START <= month <= END:
            if month not in months:
                months[month] = []
            months[month].append(url)

    for month in sorted(months):
        output_path = os.path.join(OUT, month + ".csv")
        if os.path.exists(output_path):
            print(month, "already done")
            continue

        with ThreadPoolExecutor(32) as pool:
            results = list(pool.map(download, months[month]))

        if False in results:
            print(month, "some files failed to download, run again")
            break

        table = read_month(TMP)
        daily = count_daily(table)
        daily.to_csv(output_path, index=False)

        print(month, "done,", len(table), "events")

if __name__ == "__main__":
    main()
