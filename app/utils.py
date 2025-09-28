import csv
import io
import json


def csv_to_json(csv_text: str):
    f = io.StringIO(csv_text)
    reader = csv.DictReader(f)
    rows = [r for r in reader]
    return rows