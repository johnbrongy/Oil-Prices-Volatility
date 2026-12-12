import os
import pandas as pd

OUT = "/content/drive/MyDrive/oil-volatility-project/data/processed"
TRAIN_END = "2021-12-31"
VAL_END = "2023-12-31"
GAP = 5

def main():
    market = pd.read_csv(os.path.join(OUT, "market.csv"))
    market["date"] = pd.to_datetime(market["date"])

    in_train = market["date"] <= TRAIN_END
    in_val = (market["date"] > TRAIN_END) & (market["date"] <= VAL_END)
    in_test = market["date"] > VAL_END

    train = market[in_train]
    val = market[in_val]
    test = market[in_test]

    train = train.iloc[:-GAP]
    val = val.iloc[:-GAP]

    train.to_csv(os.path.join(OUT, "train.csv"), index=False)
    val.to_csv(os.path.join(OUT, "val.csv"), index=False)
    test.to_csv(os.path.join(OUT, "test.csv"), index=False)

    print("train:", len(train), "rows, up to", train["date"].max().date())
    print("val:", len(val), "rows,", val["date"].min().date(), "to", val["date"].max().date())
    print("test:", len(test), "rows,", test["date"].min().date(), "to", test["date"].max().date())

if __name__ == "__main__":
    main()
