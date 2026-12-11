import os
import numpy as np
import pandas as pd

RAW = "/content/drive/MyDrive/oil-volatility-project/data/raw"
OUT = "/content/drive/MyDrive/oil-volatility-project/data/processed"
START = "2015-02-01"
END = "2025-12-31"

def read_fred(name):
    df = pd.read_csv(f"{RAW}/fred/{name}.csv")
    df.columns = ["date", name]
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna()
    df = df.sort_values("date")
    return df

def volatility(returns, days):
    squared_returns = returns ** 2
    rolling_total = squared_returns.rolling(days).sum()
    annual_variance = rolling_total * 252 / days
    return 100 * np.sqrt(annual_variance)

def main():
    brent = read_fred("brent")
    wti = read_fred("wti")
    ovx = read_fred("ovx")
    dollar = read_fred("dollar_index")

    df = brent.merge(wti, on="date", how="left")
    df = df.merge(ovx, on="date", how="left")
    df = df.merge(dollar, on="date", how="left")
    df = df.sort_values("date")

    df = df.ffill()

    previous_brent = df["brent"].shift(1)
    price_ratio = df["brent"] / previous_brent
    df["brent_ret"] = np.log(price_ratio)

    df["rv_d"] = volatility(df["brent_ret"], 1)
    df["rv_w"] = volatility(df["brent_ret"], 5)
    df["rv_m"] = volatility(df["brent_ret"], 22)

    df["rv_next5"] = df["rv_w"].shift(-5)
    df["spread"] = df["brent"] - df["wti"]

    previous_dollar = df["dollar_index"].shift(1)
    dollar_change = df["dollar_index"] - previous_dollar
    df["usd_ret"] = dollar_change / previous_dollar

    df["ovx"] = df["ovx"].shift(1)
    df["spread"] = df["spread"].shift(1)
    df["usd_ret"] = df["usd_ret"].shift(1)

    eia = pd.read_excel(f"{RAW}/eia/crude_inventories.xls", sheet_name="Data 1", skiprows=2)
    eia.columns = ["week", "stocks"]
    eia["week"] = pd.to_datetime(eia["week"])
    eia = eia.sort_values("week")

    previous_stocks = eia["stocks"].shift(1)
    eia["inv_change"] = eia["stocks"] - previous_stocks

    eia["date"] = eia["week"] + pd.Timedelta(days=5)
    inventory_changes = eia[["date", "inv_change"]]

    df = df.merge(inventory_changes, on="date", how="outer")
    df = df.sort_values("date")
    df["inv_change"] = df["inv_change"].ffill()

    df = df.dropna(subset=["brent"])

    gpr = pd.read_excel(f"{RAW}/gpr/gpr_daily.xls")
    gpr = gpr[["date", "GPRD", "GPRD_ACT", "GPRD_THREAT"]].copy()
    gpr.columns = ["date", "gpr", "gpr_act", "gpr_threat"]
    gpr["date"] = pd.to_datetime(gpr["date"])

    weekday = gpr["date"].dt.dayofweek
    saturday = weekday == 5
    sunday = weekday == 6

    gpr.loc[saturday, "date"] += pd.Timedelta(days=2)
    gpr.loc[sunday, "date"] += pd.Timedelta(days=1)

    grouped_dates = gpr.groupby("date")
    gpr = grouped_dates.mean()
    gpr = gpr.reset_index()

    df = df.merge(gpr, on="date", how="left")

    within_dates = (df["date"] >= START) & (df["date"] <= END)
    df = df[within_dates]
    df = df.drop(columns=["wti", "dollar_index"])

    os.makedirs(OUT, exist_ok=True)
    df.to_csv(f"{OUT}/market.csv", index=False)
    print("Saved market.csv:", len(df), "rows")

if __name__ == "__main__":
    main()