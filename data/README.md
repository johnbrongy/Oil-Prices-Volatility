# Data

## GDELT events

The GDELT files are from Feb 2015 to Dec 2025. (In google drive)

To get them, open `extract_gdelt_colab.ipynb` in google colab and run all cells. It saves one tar per month to `MyDrive/oil-volatility-project/data/raw/gdelt/` (131 files). Each tar has that month's 15-minute zip in the same format as how GDELT published the data. If Colab disconnects, run it again and it carries on from the next month.

The date range and the output folder are set at the top of `extract_gdelt.py` (`START`, `END`, `OUT`). To run it somewhere other than google colab, change `OUT` to a local folder.

Things to note: GDELT has no files at all from 15 June to 1 July 2025 and some days are missing a few 15-minute files.

## FRED

Daily prices and indexes from FRED. (In google drive)

| File | FRED series | What it is | Starts |
|---|---|---|---|
| `brent.csv` | DCOILBRENTEU | Brent price (USD per barrel) | 1987 |
| `wti.csv` | DCOILWTICO | WTI price (USD per barrel) | 1986 |
| `ovx.csv` | OVXCLS | OVX, CBOE crude oil volatility index | 2007 |
| `dollar_index.csv` | DTWEXBGS | Broad US dollar index | 2006 |

To get them, open `extract_fred_colab.ipynb` in google colab and run all cells. It saves the 4 csv files to `MyDrive/oil-volatility-project/data/raw/fred/`. It takes a few seconds and running it again just overwrites the files with the latest data.

For each csv, there are two columns: `observation_date` and the series id corresponding to the data you want. As the csvs are recorded from the years of 1987/1986 etc while the range of GDELT data is Feb 2015 - Dec 2025, the extra data will be truncated at a later step.

Things to note: days with no price (like holidays) have an empty value instead of a number. WTI also has one negative price on 20 April 2020 (-36.98), this is not an error.
