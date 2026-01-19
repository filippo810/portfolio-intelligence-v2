import pandas as pd

def load_portfolio(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    total = df["value_eur"].sum()
    df["weight"] = df["value_eur"] / total
    return df
