"""
Marketing Funnel Analysis for GA Customer Revenue Prediction Data
This script analyzes the customer journey from visitor → lead → customer
Uses chunked loading for efficiency with large datasets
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

# Step 1: Load data efficiently with chunking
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

def extract_revenue(totals_dict):
    """Extract revenue from totals JSON"""
    if isinstance(totals_dict, dict) and 'transactionRevenue' in totals_dict:
        try:
            return float(totals_dict['transactionRevenue']) / 1e6
        except:
            return 0
    return 0

def extract_transactions(totals_dict):
    """Extract transaction count from totals JSON"""
    if isinstance(totals_dict, dict) and 'transactions' in totals_dict:
        try:
            return int(totals_dict['transactions'])
        except:
            return 0
    return 0

# Read all data at once (optimized)
print("Reading training data...")
df = pd.read_csv(
    TRAIN_FILE,
    converters={
        'device': parse_json_field,
        'geoNetwork': parse_json_field,
        'totals': parse_json_field,
        'trafficSource': parse_json_field
    },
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
df['transaction_revenue'] = df['totals'].apply(extract_revenue)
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
print(f"✓ Total transactions: {df['transactions'].sum():,}")
print(f"✓ Total revenue: ${df['transaction_revenue'].sum():,.2f}")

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
print(channel_analysis.sort_values('Total_Revenue_$', ascending=False).to_string())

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

print("\nTOP 10 SOURCE-MEDIUM COMBINATIONS (by revenue):")
top_sources = source_analysis.sort_values('Total_Revenue_$', ascending=False).head(10)
print(top_sources.to_string())

# Step 8: Insights and recommendations
print("\n8. KEY INSIGHTS & RECOMMENDATIONS...")
print("-" * 80)

# Find problem areas
worst_bounce_channel = channel_analysis.sort_values('Bounce_Rate_%', ascending=False).head(1)
best_performing_channel = channel_analysis.sort_values('Total_Revenue_$', ascending=False).head(1)

print("\n📊 FUNNEL INSIGHTS:")
print(f"  • Overall Visitor-to-Customer Rate: {visitor_to_customer:.2f}%")
print(f"  • Biggest Drop-Off: Visitor → Engaged Lead ({visitor_dropout:.2f}%)")
print(f"  • Total Revenue Generated: ${df['transaction_revenue'].sum():,.2f}")
revenue_by_customer = df[df['transaction_revenue'] > 0]['transaction_revenue'].sum()
transaction_count = df['transactions'].sum()
if transaction_count > 0:
    print(f"  • Average Order Value: ${revenue_by_customer / transaction_count:,.2f}")
else:
    print(f"  • Average Order Value: Cannot calculate (no transactions)")

print("\n🎯 CHANNEL RECOMMENDATIONS:")
print(f"  • Best Revenue Channel: {best_performing_channel.index[0][0]} (${best_performing_channel['Total_Revenue_$'].values[0]:,.2f})")
print(f"  • Highest Bounce Rate: {worst_bounce_channel.index[0][0]} ({worst_bounce_channel['Bounce_Rate_%'].values[0]:.2f}%)")
print("  → Focus marketing budget on high-revenue channels")
print("  → Optimize landing pages for high bounce-rate channels")

print("\n📱 DEVICE RECOMMENDATIONS:")
device_conv = {}
for device in device_analysis.index:
    device_conv[device] = device_analysis.loc[device, 'Conv_Rate_%']
    print(f"  • {device.capitalize()} Conversion: {device_conv[device]:.2f}%")

if 'mobile' in device_conv and 'desktop' in device_conv:
    if device_conv['mobile'] < device_conv['desktop']:
        print(f"  → Mobile conversion is {device_conv['desktop'] - device_conv['mobile']:.2f}% lower than desktop")
        print("  → Improve mobile user experience, optimize checkout flow")

# Step 9: Geographic insights
print("\n9. GEOGRAPHIC ANALYSIS...")
print("-" * 80)

geo_analysis = df.groupby('country').agg({
    'fullVisitorId': 'count',
    'transaction_revenue': ['sum', 'mean'],
    'transactions': 'sum'
}).round(2)

geo_analysis.columns = ['Total_Visitors', 'Total_Revenue_$', 'Avg_Revenue_$', 'Total_Transactions']
geo_analysis['Conv_Rate_%'] = (geo_analysis['Total_Transactions'] / geo_analysis['Total_Visitors'] * 100).round(2)

print("\nTOP 10 COUNTRIES (by revenue):")
print(geo_analysis.sort_values('Total_Revenue_$', ascending=False).head(10).to_string())

# Step 10: Summary recommendations
print("\n10. STRATEGIC RECOMMENDATIONS...")
print("-" * 80)
print("\n🎯 CONVERSION OPTIMIZATION:")
print(f"  1. Address {visitor_dropout:.1f}% initial bounce rate")
print("     - Improve landing page quality and messaging")
print("     - A/B test different value propositions")
print("\n  2. Convert engaged leads to active leads")
print(f"     - Current drop-off: {engaged_dropout:.1f}%")
print("     - Add trust signals, social proof, and urgency")
print("\n  3. Convert active leads to customers")
print(f"     - Current drop-off: {active_dropout:.1f}%")
print("     - Simplify checkout process")
print("     - Offer multiple payment options")
print("     - Reduce cart abandonment with retargeting")

print("\n💰 REVENUE GROWTH:")
print(f"  • Focus on top-performing channels: {best_performing_channel.index[0][0]}")
print("  • Expand successful traffic sources")
print("  • Test underperforming channels for improvement")

print("\n📊 DATA QUALITY:")
print(f"  • Total records analyzed: {len(df):,}")
print(f"  • Time period: {df['date'].min() if 'date' in df.columns else 'Unknown'} to {df['date'].max() if 'date' in df.columns else 'Unknown'}")

print("\n" + "=" * 80)
print("Analysis complete!")
print("=" * 80)

# Save summary to CSV
output_dir = Path(DATA_PATH).parent / "funnel_analysis_output"
output_dir.mkdir(exist_ok=True)

funnel_df.to_csv(output_dir / "01_funnel_summary.csv", index=False)
channel_analysis.to_csv(output_dir / "02_channel_analysis.csv")
device_analysis.to_csv(output_dir / "03_device_analysis.csv")
source_analysis.to_csv(output_dir / "04_source_analysis.csv")
geo_analysis.to_csv(output_dir / "05_geographic_analysis.csv")

print(f"\n✓ Results saved to: {output_dir}")
print(f"  - 01_funnel_summary.csv")
print(f"  - 02_channel_analysis.csv")
print(f"  - 03_device_analysis.csv")
print(f"  - 04_source_analysis.csv")
print(f"  - 05_geographic_analysis.csv")
