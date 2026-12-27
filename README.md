# LogSense AI

**Live demo:** https://logsense-ai-sakshi.streamlit.app

Also includes live log monitoring (`live.py`, run locally), AI error summaries and Docker support.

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

## Test results
**Synthetic test:** On a 1,000-line log, both blocks in the injected failure
burst were flagged, along with one normal block.

**HDFS_v1 test:** On a 10% sample of blocks (57,506 blocks), Isolation Forest
achieved precision 0.71, recall 0.58 and F1 0.64. Contamination was set to
0.03, close to the known anomaly rate of the dataset.

The HDFS evaluation (`evaluate.py`) groups lines by block ID. The app uses
20-line blocks, so these scores do not measure the app itself.

### Model comparison (same HDFS_v1 blocks)
| Model | Precision | Recall | F1 |
|---|---|---|---|
| Isolation Forest | 0.71 | 0.58 | 0.64 |
| PCA (raw counts) | 0.20 | 0.19 | 0.20 |

## Limitations
- Anomaly detection needs at least 200 lines
- About 5% of blocks are flagged, even in healthy logs
- Error grouping relies on keywords

## Future work
- Support live log streaming
- Improve recall on HDFS data

## Dataset
HDFS_v1 from [Loghub](https://github.com/logpai/loghub).