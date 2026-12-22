from src.pipeline import load_data, ROOT

df = load_data().drop_duplicates()
sample = df.sample(500, random_state=42).drop(columns=["duration", "y"])
out = ROOT / "data" / "sample"
out.mkdir(exist_ok=True)
sample.to_csv(out / "customers_sample.csv", index=False)
print(sample.shape)