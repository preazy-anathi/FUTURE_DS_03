"""
Marketing Funnel Analysis for GA Customer Revenue Prediction Data
Uses chunked processing for memory efficiency with large datasets
"""

import pandas as pd
import numpy as np
import json
import warnings
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

# Set style for better visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

# Data path
DATA_PATH = r"C:\Users\user\Downloads\data internship\ga-customer-revenue-prediction"
TRAIN_FILE = Path(DATA_PATH) / "train.csv"

print("=" * 80)
print("MARKETING FUNNEL ANALYSIS - GA CUSTOMER REVENUE PREDICTION")
print("Using Chunked Processing for Large Dataset")
print("=" * 80)

def parse_json_field(field):
    """Safely parse JSON fields in GA data"""
    if pd.isna(field):
        return {}
    try:
        return json.loads(field)
    except:
        return {}

def extract_revenue(totals_str):
    """Extract revenue from totals JSON string"""
    try:
        totals_dict = parse_json_field(totals_str)
        if isinstance(totals_dict, dict) and 'transactionRevenue' in totals_dict:
            return float(totals_dict['transactionRevenue']) / 1e6
    except:
        pass
    return 0

def extract_transactions(totals_str):
    """Extract transaction count from totals JSON string"""
    try:
        totals_dict = parse_json_field(totals_str)
        if isinstance(totals_dict, dict) and 'transactions' in totals_dict:
            return int(totals_dict['transactions'])
    except:
        pass
    return 0

def process_chunk(chunk):
    """Process a chunk of data"""
    # Parse JSON fields
    totals_data = chunk['totals'].apply(parse_json_field)
    device_data = chunk['device'].apply(parse_json_field)
    geo_data = chunk['geoNetwork'].apply(parse_json_field)
    traffic_data = chunk['trafficSource'].apply(parse_json_field)
    
    # Extract metrics
    chunk['visits'] = totals_data.apply(lambda x: int(x.get('visits', 0)) if isinstance(x, dict) else 0)
    chunk['hits'] = totals_data.apply(lambda x: int(x.get('hits', 0)) if isinstance(x, dict) else 0)
    chunk['pageviews'] = totals_data.apply(lambda x: int(x.get('pageviews', 0)) if isinstance(x, dict) else 0)
    chunk['bounces'] = totals_data.apply(lambda x: int(x.get('bounces', 0)) if isinstance(x, dict) else 0)
    chunk['transaction_revenue'] = totals_data.apply(lambda x: float(x.get('transactionRevenue', 0)) / 1e6 if isinstance(x, dict) and 'transactionRevenue' in x else 0)
    chunk['transactions'] = totals_data.apply(lambda x: int(x.get('transactions', 0)) if isinstance(x, dict) else 0)
    
    # Extract traffic source
    chunk['source'] = traffic_data.apply(lambda x: x.get('source', 'unknown') if isinstance(x, dict) else 'unknown')
    chunk['medium'] = traffic_data.apply(lambda x: x.get('medium', 'unknown') if isinstance(x, dict) else 'unknown')
    chunk['channel'] = chunk['channelGrouping']
    
    # Extract device
    chunk['device_category'] = device_data.apply(lambda x: x.get('deviceCategory', 'unknown') if isinstance(x, dict) else 'unknown')
    
    # Extract geo
    chunk['country'] = geo_data.apply(lambda x: x.get('country', 'unknown') if isinstance(x, dict) else 'unknown')
    
    # Define funnel stages
    chunk['is_visitor'] = (chunk['visits'] >= 1).astype(int)
    chunk['is_engaged_lead'] = (chunk['pageviews'] > 1).astype(int)
    chunk['is_active_lead'] = (chunk['hits'] > 2).astype(int)
    chunk['is_customer'] = (chunk['transaction_revenue'] > 0).astype(int)
    
    return chunk

# Step 1: Load and process data in chunks
print("\n1. LOADING AND PROCESSING DATA...")
print("-" * 80)

output_dir = Path(DATA_PATH).parent / "funnel_analysis_output"
output_dir.mkdir(exist_ok=True)

# Initialize aggregation variables
total_visitors = 0
total_engaged = 0
total_active = 0
total_customers = 0
total_revenue = 0
total_transactions = 0

channel_stats = {}
device_stats = {}
source_stats = {}
geo_stats = {}

chunk_size = 100000
chunk_count = 0

# Process file in chunks
reader = pd.read_csv(TRAIN_FILE, chunksize=chunk_size)

for chunk in reader:
    chunk_count += 1
    print(f"  Processing chunk {chunk_count}...")
    
    # Process chunk
    chunk = process_chunk(chunk)
    
    # Aggregate funnel metrics
    total_visitors += chunk['is_visitor'].sum()
    total_engaged += chunk['is_engaged_lead'].sum()
    total_active += chunk['is_active_lead'].sum()
    total_customers += chunk['is_customer'].sum()
    total_revenue += chunk['transaction_revenue'].sum()
    total_transactions += chunk['transactions'].sum()
    
    # Aggregate by channel
    for channel in chunk['channel'].unique():
        if channel not in channel_stats:
            channel_stats[channel] = {'visitors': 0, 'revenue': 0, 'transactions': 0, 'bounces': 0, 'pageviews_sum': 0, 'hits_sum': 0}
        
        channel_data = chunk[chunk['channel'] == channel]
        channel_stats[channel]['visitors'] += len(channel_data)
        channel_stats[channel]['revenue'] += channel_data['transaction_revenue'].sum()
        channel_stats[channel]['transactions'] += channel_data['transactions'].sum()
        channel_stats[channel]['bounces'] += channel_data['bounces'].sum()
        channel_stats[channel]['pageviews_sum'] += channel_data['pageviews'].sum()
        channel_stats[channel]['hits_sum'] += channel_data['hits'].sum()
    
    # Aggregate by device
    for device in chunk['device_category'].unique():
        if device not in device_stats:
            device_stats[device] = {'visitors': 0, 'revenue': 0, 'transactions': 0, 'bounces': 0}
        
        device_data = chunk[chunk['device_category'] == device]
        device_stats[device]['visitors'] += len(device_data)
        device_stats[device]['revenue'] += device_data['transaction_revenue'].sum()
        device_stats[device]['transactions'] += device_data['transactions'].sum()
        device_stats[device]['bounces'] += device_data['bounces'].sum()
    
    # Aggregate by source/medium
    for (source, medium) in chunk[['source', 'medium']].drop_duplicates().values:
        key = f"{source}|{medium}"
        if key not in source_stats:
            source_stats[key] = {'visitors': 0, 'revenue': 0, 'transactions': 0, 'bounces': 0}
        
        source_data = chunk[(chunk['source'] == source) & (chunk['medium'] == medium)]
        source_stats[key]['visitors'] += len(source_data)
        source_stats[key]['revenue'] += source_data['transaction_revenue'].sum()
        source_stats[key]['transactions'] += source_data['transactions'].sum()
        source_stats[key]['bounces'] += source_data['bounces'].sum()
    
    # Aggregate by country
    for country in chunk['country'].unique():
        if country not in geo_stats:
            geo_stats[country] = {'visitors': 0, 'revenue': 0, 'transactions': 0}
        
        geo_data = chunk[chunk['country'] == country]
        geo_stats[country]['visitors'] += len(geo_data)
        geo_stats[country]['revenue'] += geo_data['transaction_revenue'].sum()
        geo_stats[country]['transactions'] += geo_data['transactions'].sum()

print(f"✓ Processed {chunk_count} chunks")
print(f"✓ Total records: {total_visitors:,}")

# Step 2: Calculate and display funnel metrics
print("\n2. FUNNEL CONVERSION ANALYSIS...")
print("-" * 80)

visitor_to_engaged = (total_engaged / total_visitors * 100) if total_visitors > 0 else 0
engaged_to_active = (total_active / total_engaged * 100) if total_engaged > 0 else 0
active_to_customer = (total_customers / total_active * 100) if total_active > 0 else 0
visitor_to_customer = (total_customers / total_visitors * 100) if total_visitors > 0 else 0

visitor_dropout = ((total_visitors - total_engaged) / total_visitors * 100) if total_visitors > 0 else 0
engaged_dropout = ((total_engaged - total_active) / total_engaged * 100) if total_engaged > 0 else 0
active_dropout = ((total_active - total_customers) / total_active * 100) if total_active > 0 else 0

funnel_data = {
    'Stage': ['Visitor', 'Engaged Lead', 'Active Lead', 'Customer'],
    'Count': [total_visitors, total_engaged, total_active, total_customers],
    'Conversion_Rate_%': [100, visitor_to_engaged, engaged_to_active, active_to_customer],
    'Drop_Off_%': [0, visitor_dropout, engaged_dropout, active_dropout]
}

funnel_df = pd.DataFrame(funnel_data)
print("\nFUNNEL STAGES:")
print(funnel_df.to_string(index=False))

# Step 3: Channel analysis
print("\n3. CHANNEL PERFORMANCE ANALYSIS...")
print("-" * 80)

channel_df = pd.DataFrame([
    {
        'Channel': channel,
        'Visitors': stats['visitors'],
        'Avg_Pageviews': round(stats['pageviews_sum'] / stats['visitors'], 2) if stats['visitors'] > 0 else 0,
        'Bounce_Rate_%': round(stats['bounces'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0,
        'Total_Revenue_$': round(stats['revenue'], 2),
        'Avg_Revenue_$': round(stats['revenue'] / stats['visitors'], 2) if stats['visitors'] > 0 else 0,
        'Conv_Rate_%': round(stats['transactions'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0,
        'Transactions': stats['transactions']
    }
    for channel, stats in channel_stats.items()
]).sort_values('Total_Revenue_$', ascending=False)

print("\nCHANNEL RANKINGS BY REVENUE:")
print(channel_df.to_string(index=False))
channel_df.to_csv(output_dir / "02_channel_analysis.csv", index=False)

# Step 4: Device analysis
print("\n4. DEVICE CATEGORY ANALYSIS...")
print("-" * 80)

device_df = pd.DataFrame([
    {
        'Device': device,
        'Visitors': stats['visitors'],
        'Bounce_Rate_%': round(stats['bounces'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0,
        'Total_Revenue_$': round(stats['revenue'], 2),
        'Avg_Revenue_$': round(stats['revenue'] / stats['visitors'], 2) if stats['visitors'] > 0 else 0,
        'Conv_Rate_%': round(stats['transactions'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0,
        'Transactions': stats['transactions']
    }
    for device, stats in device_stats.items()
])

print("\nDEVICE PERFORMANCE:")
print(device_df.to_string(index=False))
device_df.to_csv(output_dir / "03_device_analysis.csv", index=False)

# Step 5: Source analysis
print("\n5. TOP TRAFFIC SOURCES...")
print("-" * 80)

source_df = pd.DataFrame([
    {
        'Source': key.split('|')[0],
        'Medium': key.split('|')[1],
        'Visitors': stats['visitors'],
        'Bounce_Rate_%': round(stats['bounces'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0,
        'Total_Revenue_$': round(stats['revenue'], 2),
        'Conv_Rate_%': round(stats['transactions'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0
    }
    for key, stats in source_stats.items()
]).sort_values('Total_Revenue_$', ascending=False).head(15)

print("\nTOP 15 SOURCE-MEDIUM COMBINATIONS:")
print(source_df.to_string(index=False))
source_df.to_csv(output_dir / "04_source_analysis.csv", index=False)

# Step 6: Geography analysis
print("\n6. GEOGRAPHIC ANALYSIS...")
print("-" * 80)

geo_df = pd.DataFrame([
    {
        'Country': country,
        'Visitors': stats['visitors'],
        'Total_Revenue_$': round(stats['revenue'], 2),
        'Avg_Revenue_$': round(stats['revenue'] / stats['visitors'], 2) if stats['visitors'] > 0 else 0,
        'Conv_Rate_%': round(stats['transactions'] / stats['visitors'] * 100, 2) if stats['visitors'] > 0 else 0
    }
    for country, stats in geo_stats.items()
]).sort_values('Total_Revenue_$', ascending=False).head(15)

print("\nTOP 15 COUNTRIES BY REVENUE:")
print(geo_df.to_string(index=False))
geo_df.to_csv(output_dir / "05_geographic_analysis.csv", index=False)

# Step 7: Key insights
print("\n7. KEY INSIGHTS & RECOMMENDATIONS...")
print("-" * 80)

best_channel = channel_df.iloc[0] if len(channel_df) > 0 else None
best_source = source_df.iloc[0] if len(source_df) > 0 else None

print("\n📊 FUNNEL INSIGHTS:")
print(f"  • Visitor → Engaged Lead conversion: {visitor_to_engaged:.2f}% (DROP: {visitor_dropout:.1f}%)")
print(f"  • Engaged → Active Lead conversion: {engaged_to_active:.2f}% (DROP: {engaged_dropout:.1f}%)")
print(f"  • Active → Customer conversion: {active_to_customer:.2f}% (DROP: {active_dropout:.1f}%)")
print(f"  • Overall conversion rate: {visitor_to_customer:.2f}%")
print(f"  • Total revenue: ${total_revenue:,.2f}")

print("\n🎯 PRIORITY IMPROVEMENTS:")
if visitor_dropout > engaged_dropout and visitor_dropout > active_dropout:
    print(f"  1. URGENT: Fix initial bounce rate ({visitor_dropout:.1f}%)")
    print("     - Improve landing page relevance")
    print("     - Optimize page load speed")
    print("     - Enhance value proposition clarity")
elif engaged_dropout > active_dropout:
    print(f"  1. PRIORITY: Convert interested visitors ({engaged_dropout:.1f}% dropout)")
    print("     - Add social proof and testimonials")
    print("     - Improve product/service description")
    print("     - Remove friction from navigation")
else:
    print(f"  1. PRIORITY: Optimize checkout/purchase ({active_dropout:.1f}% dropout)")
    print("     - Simplify purchase process")
    print("     - Offer multiple payment options")
    print("     - Implement cart abandonment recovery")

if best_channel is not None:
    print(f"\n💰 CHANNEL STRATEGY:")
    print(f"  • Best performer: {best_channel['Channel']}")
    print(f"    Revenue: ${best_channel['Total_Revenue_$']:,.2f}")
    print(f"    Conversion rate: {best_channel['Conv_Rate_%']:.2f}%")
    print("  → Increase budget allocation to top-performing channels")

if best_source is not None:
    print(f"\n📍 SOURCE STRATEGY:")
    print(f"  • Best source: {best_source['Source']} ({best_source['Medium']})")
    print(f"    Revenue: ${best_source['Total_Revenue_$']:,.2f}")
    print("    → Focus acquisition efforts on proven sources")

device_best = device_df.loc[device_df['Total_Revenue_$'].idxmax()] if len(device_df) > 0 else None
device_worst = device_df.loc[device_df['Conv_Rate_%'].idxmin()] if len(device_df) > 0 else None

if device_best is not None and device_worst is not None:
    print(f"\n📱 DEVICE OPTIMIZATION:")
    print(f"  • Best device: {device_best['Device']} ({device_best['Conv_Rate_%']:.2f}% conversion)")
    print(f"  • Needs work: {device_worst['Device']} ({device_worst['Conv_Rate_%']:.2f}% conversion)")
    if device_worst['Conv_Rate_%'] < device_best['Conv_Rate_%']:
        print(f"    → {device_worst['Device']} is {device_best['Conv_Rate_%'] - device_worst['Conv_Rate_%']:.2f}% behind desktop")
        print(f"    → Optimize {device_worst['Device']} UX and checkout experience")

funnel_df.to_csv(output_dir / "01_funnel_summary.csv", index=False)

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
print(f"\n✓ All results saved to: {output_dir}/")
print("\nFiles generated:")
print("  • 01_funnel_summary.csv - Main conversion funnel metrics")
print("  • 02_channel_analysis.csv - Performance by traffic channel")
print("  • 03_device_analysis.csv - Performance by device type")
print("  • 04_source_analysis.csv - Performance by traffic source")
print("  • 05_geographic_analysis.csv - Performance by country")
