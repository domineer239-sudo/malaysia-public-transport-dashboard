# Malaysia Public Transport Ridership Dashboard

An interactive Streamlit dashboard for exploring Malaysia's public transportation ridership dataset.

## Features
- Dataset overview and key ridership indicators
- Four interactive visualizations: line chart, bar chart, heatmap, and stacked area chart
- Date-range and chart-specific filters
- Service comparisons, rankings, and analytical summaries
- CSV upload support and downloadable analysis outputs

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

The application looks for `ridership_headline.csv` beside `app.py` by default. A user may also upload a CSV through the sidebar.

## Data note
The source dataset contains daily observations, not hourly timestamps. It therefore supports daily ridership trend analysis but does not identify morning, afternoon, or evening peak hours.

## Deployment
This repository is configured for deployment through Streamlit Community Cloud. Set the main file path to `app.py`.
