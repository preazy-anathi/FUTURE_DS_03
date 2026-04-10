import pandas as pd
import json

def parse_json_field(field):
    if pd.isna(field):
        return {}
    try:
        return json.loads(field)
    except:
        return {}

# Read all data first
print("Reading full training dataset...")
df = pd.read_csv(r'C:\Users\user\Downloads\data internship\ga-customer-revenue-prediction\train.csv', 
                 converters={'totals': parse_json_field})

print(f"Dataset shape: {df.shape}")
print(f"Total transactions: {df['totals'].apply(lambda x: x.get('transactions', 0) if isinstance(x, dict) else 0).sum()}")
print(f"Total revenue: {df['totals'].apply(lambda x: x.get('transactionRevenue', 0) if isinstance(x, dict) else 0).sum()}")

# Find rows with revenue
revenue = df['totals'].apply(lambda x: int(x.get('transactionRevenue', 0)) if isinstance(x, dict) else 0)
print(f"\nRows with revenue: {(revenue > 0).sum()}")
print("\nSample rows with revenue:")
revenue_rows = df[revenue > 0].head(3)
for idx, row in revenue_rows.iterrows():
    print(f"  {row['totals']}")
