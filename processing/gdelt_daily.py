import os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor

RAW = "/content/drive/MyDrive/oil-volatility-project/data/raw/gdelt"
OUT = "/content/drive/MyDrive/oil-volatility-project/data/processed/gdelt_daily"
TMP = "gdelt_tmp"

COLUMN_NUMBERS = [7, 17, 29, 30, 31, 34, 59]
COLUMN_NAMES = [
    "actor1", "actor2", "quad_class",
    "goldstein", "mentions", "tone", "date_added",
]

FEATURES = [
    "events", "goldstein", "tone",
    "mentions", "conflict", "cooperation",
]

def read_file(path):
    try:
        table = pd.read_csv(path, sep="\t", header=None, usecols=COLUMN_NUMBERS)
    except pd.errors.EmptyDataError:
        return None

    table.columns = COLUMN_NAMES
    table = table.dropna(subset=["actor1", "actor2"])
    return table

def read_month(tar_path):
    os.makedirs(TMP, exist_ok=True)
    os.system(f"tar -xf {tar_path} -C {TMP}")

    paths = []
    for filename in sorted(os.listdir(TMP)):
        path = os.path.join(TMP, filename)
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

    for filename in sorted(os.listdir(RAW)):
        month = filename.replace("export_", "").replace(".tar", "")
        output_path = os.path.join(OUT, month + ".csv")

        if os.path.exists(output_path):
            print(month, "already done")
            continue

        table = read_month(os.path.join(RAW, filename))
        daily = count_daily(table)
        daily.to_csv(output_path, index=False)

        print(month, "done,", len(table), "events")

if __name__ == "__main__":
    main()
