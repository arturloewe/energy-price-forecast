# Analysis and Forecasting of DE/LU Day-Ahead Electricity Prices

An empirical investigation of fundamental drivers in the DE/LU day-ahead electricity market.

## Objective
This project examines price formation in the DE/LU bidding zone. The goal is to quantify the impact of variable renewable energy generation and residual load on hourly spot prices (merit-order effect) using fundamental market data.

## Key Concepts Covered
* Merit-order effect and supply curve dynamics
* Non-linear impact of residual load on price spikes and negative prices
* Statistical forecasting using market fundamentals and temporal lag variables

## Data Sources
* **ENTSO-E Transparency Platform:** Day-ahead prices, load forecasts, wind, and solar power generation.

## Project Structure
```text
├── data/
├── notebooks/          # Exploratory analysis and visualizations
│   └── eda.ipynb
├── src/                # Python scripts for data collection and modeling
│   ├── data_loader.py
│   ├── features.py
│   └── train.py
├── .gitignore
├── requirements.txt
└── README.md