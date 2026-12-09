# Data

## GDELT events

The GDELT files are from Feb 2015 to Dec 2025. (In google drive)

To get them, open `extract_gdelt_colab.ipynb` in google colab and run all cells. It saves one tar per month to `MyDrive/oil-volatility-project/data/raw/gdelt/` (131 files). Each tar has that month's 15-minute zip in the same format as how GDELT published the data. If Colab disconnects, run it again and it carries on from the next month.

The date range and the output folder are set at the top of `extract_gdelt.py` (`START`, `END`, `OUT`). To run it somewhere other than google colab, change `OUT` to a local folder.

Things to note: GDELT has no files at all from 15 June to 1 July 2025 and some days are missing a few 15-minute files.
