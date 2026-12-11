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

## EIA crude inventories

Weekly US crude oil inventories from the EIA. Each unit is a thousand barrels and data collection starts from 1982.

To get it, open `extract_eia_colab.ipynb` in google colab and run all cells. It saves `crude_inventories.xls` to `MyDrive/oil-volatility-project/data/raw/eia/`. Running it again overwrites it with the latest data.

If you are using pandas, note that you need xlrd to open .xls files (`pip install xlrd`).

Things to note: The date recorded in the first column is the Friday that the week ends on. However, the EIA only releases the stock value on the following Wednesday. Hence we need to map each stock value to the following Wednesday of the date recorded in the date column.

## GPR index

Daily geopolitical risk (GPR) index from Caldara and Iacoviello. Source is from https://www.matteoiacoviello.com/gpr.htm and year of collection Starts from 1985. (In google drive)

To get it, open `extract_gpr_colab.ipynb` in google colab and run all cells. It saves `gpr_daily.xls` to `MyDrive/oil-volatility-project/data/raw/gpr/`. Running it again overwrites it with the latest data.

The main index we should focus on is `GPRD`. `GPRD_ACT` measures news about geopolitical conflicts actually happening and `GPRD_THREAT` measures news about risks that might happen.`GPRD_MA7` and `GPRD_MA30` are the averages of `GPRD` over 7 and 30 days respectively. `N10D` is the number of news articles that day. The index has been scaled such that the average of the daily GPR value over every day from 1985-2019 is 100. If you are using pandas, note that you need xlrd to open .xls files

Things to note: it has every calendar day including weekends, while oil prices only have weekdays.
