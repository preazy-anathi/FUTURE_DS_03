import pandas as pd
import json

def parse_json_field(field):
    if pd.isna(field):
        return {}
    try:
        return json.loads(field)
    except:
        return {}

# Check a few rows
df = pd.read_csv(r'C:\Users\user\Downloads\data internship\ga-customer-revenue-prediction\train.csv', 
                 converters={'totals': parse_json_field},
                 nrows=100)

# Check what's in totals
print('Sample totals fields:')
for i, totals in enumerate(df['totals'].head(5)):
    print(f'Row {i}: {totals}')

print(f'\nTotal transactions in sample: {df["totals"].apply(lambda x: x.get("transactions", 0) if isinstance(x, dict) else 0).sum()}')
print(f'Total revenue in sample: {df["totals"].apply(lambda x: x.get("transactionRevenue", 0) if isinstance(x, dict) else 0).sum()}')
