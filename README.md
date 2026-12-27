# LogSense AI

A web app that finds unusual activity and groups related errors in server logs.

![Dashboard](images/dashboard.png)
![Anomaly detection](images/anomalies.png)

## Features
- Finds log templates using Drain3
- Flags unusual blocks of 20 lines using Isolation Forest
- Groups error templates using TF-IDF and DBSCAN
- Shows results in a Streamlit dashboard

## Run it (Windows)
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python make_sample.py
streamlit run app.py
```
Then upload `big_sample.log`.

## Test result
On a synthetic 1,000-line log, both blocks in the injected failure burst
were flagged, along with one normal block. This is not a real-world benchmark.

## Limitations
- Anomaly detection needs at least 200 lines
- About 5% of blocks are flagged, even in healthy logs
- Error grouping relies on keywords

## Future work
- Evaluate on the HDFS dataset
- Support live log streaming