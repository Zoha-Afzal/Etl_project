import pandas as pd
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(PROJECT_ROOT, "data", "products.csv")


def extract():
    df = pd.read_csv(CSV_PATH)
    return df.to_dict(orient="records")
