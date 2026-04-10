"""
Marketing Funnel Analysis for GA Customer Revenue Prediction Data
This script analyzes the customer journey from visitor → lead → customer
"""

import pandas as pd
import numpy as np
import json
import warnings
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

warnings.filterwarnings('ignore')

# Set style for better visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

# Data path
DATA_PATH = r"C:\Users\user\Downloads\data internship\ga-customer-revenue-prediction"
TRAIN_FILE = Path(DATA_PATH) / "train.csv"

print("=" * 80)
print("MARKETING FUNNEL ANALYSIS - GA CUSTOMER REVENUE PREDICTION")
print("=" * 80)

# Step 1: Load data with proper JSON parsing
print("\n1. LOADING DATA...")
print("-" * 80)

def parse_json_field(field):
    """Safely parse JSON fields in GA data"""
    if pd.isna(field):
        return {}
    try:
        return json.loads(field)
    except:
        return {}

# Load data with converters for JSON fields
converters = {
    'device': parse_json_field,
    'geoNetwork': parse_json_field,
    'totals': parse_json_field,
    'trafficSource': parse_json_field
}

# Read first batch to understand structure
print("Reading training data (this may take a moment)...")
df = pd.read_csv(
    TRAIN_FILE,
    converters=converters,
    low_memory=False
)

print(f"✓ Loaded {len(df):,} rows")
print(f"✓ Columns: {list(df.columns)}")

# Step 2: Extract funnel metrics from nested JSON
print("\n2. EXTRACTING FUNNEL METRICS...")
print("-" * 80)

# Extract totals fields
df['visits'] = df['totals'].apply(lambda x: int(x.get('visits', 0)) if isinstance(x, dict) else 0)
df['hits'] = df['totals'].apply(lambda x: int(x.get('hits', 0)) if isinstance(x, dict) else 0)
df['pageviews'] = df['totals'].apply(lambda x: int(x.get('pageviews', 0)) if isinstance(x, dict) else 0)
df['bounces'] = df['totals'].apply(lambda x: int(x.get('bounces', 0)) if isinstance(x, dict) else 0)

# Revenue is stored as a string in the JSON, need to convert
def extract_revenue(x):
    if isinstance(x, dict) and 'transactionRevenue' in x:
        try:
            return float(x['transactionRevenue']) / 1e6
        except:
            return 0
    return 0

df['transaction_revenue'] = df['totals'].apply(extract_revenue)

# Extract transactions count (also stored as string)
def extract_transactions(x):
    if isinstance(x, dict) and 'transactions' in x:
        try:
            return int(x['transactions'])
        except:
            return 0
    return 0

df['transactions'] = df['totals'].apply(extract_transactions)

# Extract traffic source
df['source'] = df['trafficSource'].apply(lambda x: x.get('source', 'unknown') if isinstance(x, dict) else 'unknown')
df['medium'] = df['trafficSource'].apply(lambda x: x.get('medium', 'unknown') if isinstance(x, dict) else 'unknown')
df['campaign'] = df['trafficSource'].apply(lambda x: x.get('campaign', '(not set)') if isinstance(x, dict) else '(not set)')

# Extract device info
df['device_category'] = df['device'].apply(lambda x: x.get('deviceCategory', 'unknown') if isinstance(x, dict) else 'unknown')
df['is_mobile'] = df['device'].apply(lambda x: x.get('isMobile', False) if isinstance(x, dict) else False)

# Extract geo info
df['country'] = df['geoNetwork'].apply(lambda x: x.get('country', 'unknown') if isinstance(x, dict) else 'unknown')

print(f"✓ Extracted funnel metrics from JSON fields")
print(f"✓ Transaction revenue range: ${df['transaction_revenue'].min():.2f} - ${df['transaction_revenue'].max():.2f}")
print(f"✓ Transactions: {df['transactions'].sum():,} total")

# Step 3: Define funnel stages
print("\n3. DEFINING FUNNEL STAGES...")
print("-" * 80)

# Funnel stages:
# Stage 1: Visitor - has at least 1 visit
# Stage 2: Engaged Lead - has more than 1 pageview (showed interest)
# Stage 3: Active Lead - spent time on site (multiple hits) or made multiple pages
# Stage 4: Customer - made a purchase (transaction_revenue > 0)

df['is_visitor'] = (df['visits'] >= 1).astype(int)
df['is_engaged_lead'] = (df['pageviews'] > 1).astype(int)
df['is_active_lead'] = (df['hits'] > 2).astype(int)
df['is_customer'] = (df['transaction_revenue'] > 0).astype(int)

print("Funnel Stages Defined:")
print("  • Stage 1 (Visitor): At least 1 visit")
print("  • Stage 2 (Engaged Lead): More than 1 pageview")
print("  • Stage 3 (Active Lead): More than 2 hits")
print("  • Stage 4 (Customer): Generated revenue > $0")

# Step 4: Calculate funnel metrics
print("\n4. CALCULATING FUNNEL METRICS...")
print("-" * 80)

total_visitors = df['is_visitor'].sum()
engaged_leads = df['is_engaged_lead'].sum()
active_leads = df['is_active_lead'].sum()
total_customers = df['is_customer'].sum()

# Conversion rates
visitor_to_engaged = (engaged_leads / total_visitors * 100) if total_visitors > 0 else 0
engaged_to_active = (active_leads / engaged_leads * 100) if engaged_leads > 0 else 0
active_to_customer = (total_customers / active_leads * 100) if active_leads > 0 else 0
visitor_to_customer = (total_customers / total_visitors * 100) if total_visitors > 0 else 0

# Drop-off rates
visitor_dropout = ((total_visitors - engaged_leads) / total_visitors * 100) if total_visitors > 0 else 0
engaged_dropout = ((engaged_leads - active_leads) / engaged_leads * 100) if engaged_leads > 0 else 0
active_dropout = ((active_leads - total_customers) / active_leads * 100) if active_leads > 0 else 0

# Create funnel summary
funnel_summary = {
    'Stage': ['Visitor', 'Engaged Lead', 'Active Lead', 'Customer'],
    'Count': [total_visitors, engaged_leads, active_leads, total_customers],
    'Conversion_Rate_%': [100, visitor_to_engaged, engaged_to_active, active_to_customer],
    'Drop_Off_%': [0, visitor_dropout, engaged_dropout, active_dropout],
    'Revenue_$': [0, 
                  df[df['is_engaged_lead'] == 1]['transaction_revenue'].sum(),
                  df[df['is_active_lead'] == 1]['transaction_revenue'].sum(),
                  df[df['is_customer'] == 1]['transaction_revenue'].sum()]
}

funnel_df = pd.DataFrame(funnel_summary)

print("\nFUNNEL CONVERSION RATES:")
print(funnel_df.to_string(index=False))

# Step 5: Analysis by channel
print("\n5. ANALYZING BY CHANNEL...")
print("-" * 80)

channel_analysis = df.groupby('channelGrouping').agg({
    'fullVisitorId': 'count',
    'pageviews': 'mean',
    'hits': 'mean',
    'bounces': 'sum',
    'transaction_revenue': ['sum', 'mean'],
    'transactions': 'sum'
}).round(2)

channel_analysis.columns = ['Total_Visitors', 'Avg_Pageviews', 'Avg_Hits', 'Total_Bounces', 'Total_Revenue_$', 'Avg_Revenue_$', 'Total_Transactions']
channel_analysis['Conv_Rate_%'] = (channel_analysis['Total_Transactions'] / channel_analysis['Total_Visitors'] * 100).round(2)
channel_analysis['Bounce_Rate_%'] = (channel_analysis['Total_Bounces'] / channel_analysis['Total_Visitors'] * 100).round(2)

print("\nCHANNEL PERFORMANCE:")
print(channel_analysis.sort_values('Conv_Rate_%', ascending=False).to_string())

# Step 6: Analysis by device
print("\n6. ANALYZING BY DEVICE...")
print("-" * 80)

device_analysis = df.groupby('device_category').agg({
    'fullVisitorId': 'count',
    'pageviews': 'mean',
    'bounces': 'sum',
    'transaction_revenue': ['sum', 'mean'],
    'transactions': 'sum'
}).round(2)

device_analysis.columns = ['Total_Visitors', 'Avg_Pageviews', 'Total_Bounces', 'Total_Revenue_$', 'Avg_Revenue_$', 'Total_Transactions']
device_analysis['Conv_Rate_%'] = (device_analysis['Total_Transactions'] / device_analysis['Total_Visitors'] * 100).round(2)
device_analysis['Bounce_Rate_%'] = (device_analysis['Total_Bounces'] / device_analysis['Total_Visitors'] * 100).round(2)

print("\nDEVICE CATEGORY PERFORMANCE:")
print(device_analysis.to_string())

# Step 7: Analysis by source/medium
print("\n7. ANALYZING BY TRAFFIC SOURCE...")
print("-" * 80)

source_analysis = df.groupby(['source', 'medium']).agg({
    'fullVisitorId': 'count',
    'bounces': 'sum',
    'transaction_revenue': ['sum', 'mean'],
    'transactions': 'sum'
}).round(2)

source_analysis.columns = ['Total_Visitors', 'Total_Bounces', 'Total_Revenue_$', 'Avg_Revenue_$', 'Total_Transactions']
source_analysis['Conv_Rate_%'] = (source_analysis['Total_Transactions'] / source_analysis['Total_Visitors'] * 100).round(2)
source_analysis['Bounce_Rate_%'] = (source_analysis['Total_Bounces'] / source_analysis['Total_Visitors'] * 100).round(2)

print("\nTOP 10 SOURCE-MEDIUM COMBINATIONS (by visitors):")
print(source_analysis.sort_values('Total_Visitors', ascending=False).head(10).to_string())

# Step 8: Insights and recommendations
print("\n8. KEY INSIGHTS & RECOMMENDATIONS...")
print("-" * 80)

# Find problem areas
worst_bounce_channel = channel_analysis.sort_values('Bounce_Rate_%', ascending=False).head(1)
best_performing_channel = channel_analysis.sort_values('Conv_Rate_%', ascending=False).head(1)

print("\n📊 FUNNEL INSIGHTS:")
print(f"  • Overall Visitor-to-Customer Rate: {visitor_to_customer:.2f}%")
print(f"  • Biggest Drop-Off: Visitor → Engaged Lead ({visitor_dropout:.2f}%)")
print(f"  • Total Revenue Generated: ${df['transaction_revenue'].sum():,.2f}")
print(f"  • Average Order Value: ${df[df['transaction_revenue'] > 0]['transaction_revenue'].mean():,.2f}")

print("\n🎯 CHANNEL RECOMMENDATIONS:")
print(f"  • Best Performer: {best_performing_channel.index[0][0]} ({best_performing_channel['Conv_Rate_%'].values[0]:.2f}% conversion)")
print(f"  • Highest Bounce: {worst_bounce_channel.index[0][0]} ({worst_bounce_channel['Bounce_Rate_%'].values[0]:.2f}% bounce rate)")
print("  → Double down on high-performing channels")
print("  → Optimize checkout process for mobile to improve conversion")

print("\n📱 DEVICE RECOMMENDATIONS:")
mobile_conv = device_analysis.loc['mobile', 'Conv_Rate_%'] if 'mobile' in device_analysis.index else 0
desktop_conv = device_analysis.loc['desktop', 'Conv_Rate_%'] if 'desktop' in device_analysis.index else 0
print(f"  • Mobile Conversion: {mobile_conv:.2f}%")
print(f"  • Desktop Conversion: {desktop_conv:.2f}%")
if mobile_conv < desktop_conv:
    print("  → Mobile conversion is lagging - optimize mobile experience")

print("\n" + "=" * 80)
print("Analysis complete! Sample data analyzed.")
print("=" * 80)

# Save summary to CSV
output_dir = Path(DATA_PATH).parent / "funnel_analysis_output"
output_dir.mkdir(exist_ok=True)

funnel_df.to_csv(output_dir / "funnel_summary.csv", index=False)
channel_analysis.to_csv(output_dir / "channel_analysis.csv")
device_analysis.to_csv(output_dir / "device_analysis.csv")
source_analysis.to_csv(output_dir / "source_analysis.csv")

print(f"\n✓ Results saved to: {output_dir}")
