# Predicting Oil Prices Volatility
Goal of this project is to build a machine learning system that forecasts the short term volatility of oil prices from geopolitical events. In particular, the model will learn which countries and events will contribute to the highest volatility in oil prices and how these influences affect global oil producers and consumers. 

The model takes as input:
- News and geopolitical events, linked to countries
- USD index, weekly US crude inventories and the Brent-WTI spread

The model takes as output:
- Forecast of Brent realised volatility over the next 5 trading days
- An explanation of which countries or events contributed most to that forecast

There will be 3 main types of data:
- Geopolitical and news events, from GDELT 2.0 Global Knowledge Graph.
- Financial market and indicators of oil prices. E.g. Brent and WTI spot prices, OVX, USD crude inventories, strength of USD
