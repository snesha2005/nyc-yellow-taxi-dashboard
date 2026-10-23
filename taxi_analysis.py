import pandas as pd

df = pd.read_parquet ("data/yellow_tripdata_2024-01.parquet")

print("NYC Yellow Taxi Data Analysis")
print("-" * 35)
print(f"Total trips: {len(df):,}")
print(f"Total columns: {len(df.columns)}")

print(f"Average trip distance: {df['trip_distance'].mean():.2f}miles")
print(f"Average total charge: ${df['total_amount'].mean():.2f}")

df.head(1000).to_csv("output/taxi_sample.csv", index=False)
