import os
import pandas as pd

OUT = "/content/drive/MyDrive/oil-volatility-project/data/processed"
TOP_N = 30

OIL_COUNTRIES = [
    "USA", "SAU", "RUS", "CAN", "IRQ", "CHN", "ARE", "BRA",
    "IRN", "KWT", "NOR", "MEX", "KAZ", "QAT", "NGA", "LBY",
    "DZA", "AGO", "VEN", "OMN", "IND", "JPN", "KOR", "DEU",
]

REGIONS = [
    "AFR", "ASA", "BLK", "CAS", "CAU", "CEU", "CFR", "CRB",
    "EAF", "EEU", "EIN", "EUR", "LAM", "MDT", "MEA", "NAF",
    "NMR", "PGS", "SAF", "SAM", "SAS", "SCN", "SEA", "WAF",
    "WST",
]

FEATURES = [
    "events", "goldstein", "tone",
    "mentions", "conflict", "cooperation",
]


def read_daily_files():
    folder = os.path.join(OUT, "gdelt_daily")
    filenames = sorted(os.listdir(folder))
    tables = []

    for filename in filenames:
        path = os.path.join(folder, filename)
        table = pd.read_csv(path)
        table["date"] = pd.to_datetime(table["date"])
        tables.append(table)

    return pd.concat(tables, ignore_index=True)


def choose_countries(pairs):
    is_region = pairs["actor1"].isin(REGIONS)
    country_rows = pairs[~is_region]

    totals = country_rows.groupby("actor1")["events"].sum()
    totals = totals.sort_values(ascending=False)
    top_countries = totals.head(TOP_N)

    countries = list(top_countries.index)

    for country in OIL_COUNTRIES:
        if country not in countries:
            countries.append(country)

    return sorted(countries)


def main():
    pairs = read_daily_files()
    countries = choose_countries(pairs)
    print(len(countries), "countries:", countries)

    first_selected = pairs["actor1"].isin(countries)
    second_selected = pairs["actor2"].isin(countries)
    pairs = pairs[first_selected | second_selected].copy()

    market = pd.read_csv(os.path.join(OUT, "market.csv"))
    market["date"] = pd.to_datetime(market["date"])

    trading_days = market[["date"]].copy()
    trading_days["trading_day"] = trading_days["date"]

    first_day = market["date"].min()
    last_day = market["date"].max()
    all_dates = pd.date_range(first_day, last_day)

    calendar = pd.DataFrame({"date": all_dates})
    calendar = calendar.merge(trading_days, on="date", how="left")

    calendar["trading_day"] = calendar["trading_day"].shift(-1)
    calendar["trading_day"] = calendar["trading_day"].bfill()

    pairs = pairs.merge(calendar, on="date", how="inner")
    pairs = pairs.dropna(subset=["trading_day"])
    pairs["date"] = pairs["trading_day"]

    first = pairs.copy()
    first["country"] = first["actor1"]

    different_countries = pairs["actor1"] != pairs["actor2"]
    second = pairs[different_countries].copy()
    second["country"] = second["actor2"]

    nodes = pd.concat([first, second], ignore_index=True)
    nodes = nodes[nodes["country"].isin(countries)]

    nodes = nodes.groupby(["date", "country"])[FEATURES].sum()
    nodes = nodes.reset_index()

    first_selected = pairs["actor1"].isin(countries)
    second_selected = pairs["actor2"].isin(countries)

    edges = pairs[first_selected & second_selected].copy()
    edges = edges[edges["actor1"] != edges["actor2"]]

    edges = edges.groupby(["date", "actor1", "actor2"])[FEATURES].sum()
    edges = edges.reset_index()

    nodes["goldstein"] = nodes["goldstein"] / nodes["events"]
    nodes["tone"] = nodes["tone"] / nodes["events"]

    edges["goldstein"] = edges["goldstein"] / edges["events"]
    edges["tone"] = edges["tone"] / edges["events"]

    nodes.to_csv(os.path.join(OUT, "nodes.csv"), index=False)
    edges.to_csv(os.path.join(OUT, "edges.csv"), index=False)

    print("Saved nodes.csv:", len(nodes), "rows")
    print("Saved edges.csv:", len(edges), "rows")


if __name__ == "__main__":
    main()