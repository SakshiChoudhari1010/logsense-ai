import re
from collections import Counter, defaultdict

import pandas as pd
from drain3 import TemplateMiner
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score

labels = pd.read_csv("data/anomaly_label.csv").sample(frac=0.1, random_state=42)
truth = dict(zip(labels["BlockId"], labels["Label"] == "Anomaly"))

miner = TemplateMiner()
blocks = defaultdict(Counter)
block_re = re.compile(r"blk_-?\d+")
ip_re = re.compile(r"/?\d+\.\d+\.\d+\.\d+(:\d+)?")

with open("data/HDFS.log", errors="ignore") as f:
    for number, line in enumerate(f, 1):
        if number % 1_000_000 == 0:
            print(f"Read {number:,} lines")
        ids = {b for b in block_re.findall(line) if b in truth}
        if not ids:
            continue
        message = line.strip().split(": ", 1)[-1]
        message = ip_re.sub("<IP>", block_re.sub("<BLK>", message))
        event = miner.add_log_message(message)["cluster_id"]
        for b in ids:
            blocks[b][event] += 1

counts = pd.DataFrame.from_dict(blocks, orient="index").fillna(0)
actual = [truth[b] for b in counts.index]

model = IsolationForest(contamination=0.03, random_state=42)
predicted = model.fit_predict(counts) == -1

print("Blocks tested:", len(counts))
print("Real anomalies:", sum(actual))
print("Flagged:", predicted.sum())
print(f"Precision: {precision_score(actual, predicted):.2f}")
print(f"Recall:    {recall_score(actual, predicted):.2f}")
print(f"F1 score:  {f1_score(actual, predicted):.2f}")

from sklearn.decomposition import PCA

pca = PCA(n_components=0.95)
rebuilt = pca.inverse_transform(pca.fit_transform(counts))
error = ((counts.values - rebuilt) ** 2).sum(axis=1)

pca_predicted = error > pd.Series(error).quantile(0.97)

print("\nPCA results")
print("Flagged:", pca_predicted.sum())
print(f"Precision: {precision_score(actual, pca_predicted):.2f}")
print(f"Recall:    {recall_score(actual, pca_predicted):.2f}")
print(f"F1 score:  {f1_score(actual, pca_predicted):.2f}")