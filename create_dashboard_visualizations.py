"""
Marketing Funnel Analysis - Dashboard Visualizations
Creates comprehensive visualizations from the analysis CSV files
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import warnings

warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Output directory
OUTPUT_DIR = Path(r"C:\Users\user\Downloads\data internship\funnel_analysis_output")
VIZ_DIR = OUTPUT_DIR / "visualizations"
VIZ_DIR.mkdir(exist_ok=True)

print("=" * 80)
print("GENERATING MARKETING FUNNEL DASHBOARD VISUALIZATIONS")
print("=" * 80)

# Load data
print("\n1. Loading data files...")
funnel_df = pd.read_csv(OUTPUT_DIR / "01_funnel_summary.csv")
channel_df = pd.read_csv(OUTPUT_DIR / "02_channel_analysis.csv")
device_df = pd.read_csv(OUTPUT_DIR / "03_device_analysis.csv")
source_df = pd.read_csv(OUTPUT_DIR / "04_source_analysis.csv")
geo_df = pd.read_csv(OUTPUT_DIR / "05_geographic_analysis.csv")

print("✓ Data loaded successfully")

# ============================================================================
# VISUALIZATION 1: FUNNEL CHART (Main Funnel)
# ============================================================================
print("\n2. Creating Funnel Chart...")

fig, ax = plt.subplots(figsize=(12, 8))

stages = funnel_df['Stage'].tolist()
counts = funnel_df['Count'].tolist()
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

# Normalize for funnel shape
max_count = max(counts)
widths = [count / max_count * 10 for count in counts]

# Create bars with decreasing width
y_pos = np.arange(len(stages))
for i, (stage, count, width, color) in enumerate(zip(stages, counts, widths, colors)):
    ax.barh(i, width, height=0.6, color=color, alpha=0.8, edgecolor='black', linewidth=2)
    
    # Add labels on bars
    ax.text(width/2, i, f'{stage}\n{count:,} users\n({funnel_df.iloc[i]["Conversion_Rate_%"]:.1f}%)', 
            ha='center', va='center', fontsize=11, fontweight='bold', color='white')

ax.set_yticks(y_pos)
ax.set_yticklabels([])
ax.set_xlim(0, 11)
ax.set_xticks([])
ax.set_title('Marketing Funnel: Visitor to Customer Conversion', fontsize=16, fontweight='bold', pad=20)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
ax.spines['left'].set_visible(False)

plt.tight_layout()
plt.savefig(VIZ_DIR / "01_funnel_chart.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 01_funnel_chart.png")
plt.close()

# ============================================================================
# VISUALIZATION 2: FUNNEL CONVERSION RATES
# ============================================================================
print("3. Creating Conversion Rates Chart...")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Conversion rates
conv_rates = funnel_df['Conversion_Rate_%'].tolist()
stages_short = ['Visitor', 'Engaged\nLead', 'Active\nLead', 'Customer']
colors_conv = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

ax1.bar(stages_short, conv_rates, color=colors_conv, alpha=0.8, edgecolor='black', linewidth=2)
ax1.set_ylabel('Conversion Rate (%)', fontsize=12, fontweight='bold')
ax1.set_title('Conversion Rate by Stage', fontsize=14, fontweight='bold')
ax1.set_ylim(0, 110)

for i, (stage, rate) in enumerate(zip(stages_short, conv_rates)):
    ax1.text(i, rate + 2, f'{rate:.1f}%', ha='center', fontweight='bold', fontsize=11)

ax1.grid(axis='y', alpha=0.3)

# Drop-off rates
drop_rates = funnel_df['Drop_Off_%'].tolist()
colors_drop = ['#cccccc', '#E74C3C', '#E67E22', '#D32F2F']

ax2.bar(stages_short, drop_rates, color=colors_drop, alpha=0.8, edgecolor='black', linewidth=2)
ax2.set_ylabel('Drop-Off Rate (%)', fontsize=12, fontweight='bold')
ax2.set_title('Drop-Off Rate by Stage', fontsize=14, fontweight='bold')
ax2.set_ylim(0, 110)

for i, (stage, rate) in enumerate(zip(stages_short, drop_rates)):
    if rate > 0:
        ax2.text(i, rate + 2, f'{rate:.1f}%', ha='center', fontweight='bold', fontsize=11)

ax2.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "02_conversion_rates.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 02_conversion_rates.png")
plt.close()

# ============================================================================
# VISUALIZATION 3: CHANNEL PERFORMANCE
# ============================================================================
print("4. Creating Channel Performance Chart...")

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Sort by revenue
channel_sorted = channel_df.sort_values('Total_Revenue_$', ascending=True)

# Revenue by channel
ax1.barh(channel_sorted['Channel'], channel_sorted['Total_Revenue_$'], color='#2E86AB', alpha=0.8, edgecolor='black')
ax1.set_xlabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Total Revenue by Channel', fontsize=13, fontweight='bold')
ax1.grid(axis='x', alpha=0.3)

# Visitors by channel
channel_sorted_visitors = channel_df.sort_values('Visitors', ascending=True)
ax2.barh(channel_sorted_visitors['Channel'], channel_sorted_visitors['Visitors'], color='#A23B72', alpha=0.8, edgecolor='black')
ax2.set_xlabel('Number of Visitors', fontsize=11, fontweight='bold')
ax2.set_title('Visitor Volume by Channel', fontsize=13, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

# Bounce rate by channel
channel_sorted_bounce = channel_df.sort_values('Bounce_Rate_%', ascending=True)
colors_bounce = ['#2ECC71' if x < 40 else '#F39C12' if x < 50 else '#E74C3C' 
                 for x in channel_sorted_bounce['Bounce_Rate_%']]
ax3.barh(channel_sorted_bounce['Channel'], channel_sorted_bounce['Bounce_Rate_%'], 
         color=colors_bounce, alpha=0.8, edgecolor='black')
ax3.set_xlabel('Bounce Rate (%)', fontsize=11, fontweight='bold')
ax3.set_title('Bounce Rate by Channel', fontsize=13, fontweight='bold')
ax3.axvline(50, color='red', linestyle='--', alpha=0.5, label='50% Average')
ax3.legend()
ax3.grid(axis='x', alpha=0.3)

# Average revenue per visitor
channel_sorted_arpu = channel_df.sort_values('Avg_Revenue_$', ascending=True)
ax4.barh(channel_sorted_arpu['Channel'], channel_sorted_arpu['Avg_Revenue_$'], 
         color='#F18F01', alpha=0.8, edgecolor='black')
ax4.set_xlabel('Avg Revenue per Visitor ($)', fontsize=11, fontweight='bold')
ax4.set_title('Revenue Efficiency by Channel', fontsize=13, fontweight='bold')
ax4.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "03_channel_performance.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 03_channel_performance.png")
plt.close()

# ============================================================================
# VISUALIZATION 4: DEVICE PERFORMANCE
# ============================================================================
print("5. Creating Device Performance Chart...")

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

devices = device_df['Device'].tolist()
colors_device = ['#2E86AB', '#F18F01', '#A23B72']

# Visitor distribution
ax1.pie(device_df['Visitors'], labels=devices, autopct='%1.1f%%', colors=colors_device, 
        startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
ax1.set_title('Traffic Distribution by Device', fontsize=13, fontweight='bold')

# Revenue distribution
ax2.pie(device_df['Total_Revenue_$'], labels=devices, autopct='%1.1f%%', colors=colors_device,
        startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
ax2.set_title('Revenue Distribution by Device', fontsize=13, fontweight='bold')

# Bounce rate comparison
ax3.bar(devices, device_df['Bounce_Rate_%'], color=colors_device, alpha=0.8, edgecolor='black', linewidth=2)
ax3.set_ylabel('Bounce Rate (%)', fontsize=11, fontweight='bold')
ax3.set_title('Bounce Rate by Device', fontsize=13, fontweight='bold')
ax3.set_ylim(0, 60)
ax3.axhline(50, color='red', linestyle='--', alpha=0.5, label='50% Average')
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

for i, (device, rate) in enumerate(zip(devices, device_df['Bounce_Rate_%'])):
    ax3.text(i, rate + 1, f'{rate:.1f}%', ha='center', fontweight='bold', fontsize=10)

# Revenue per visitor - The Crisis
revenue_per = device_df['Avg_Revenue_$'].tolist()
ax4.bar(devices, revenue_per, color=colors_device, alpha=0.8, edgecolor='black', linewidth=2)
ax4.set_ylabel('Revenue per Visitor ($)', fontsize=11, fontweight='bold')
ax4.set_title('Revenue Efficiency by Device (THE MOBILE GAP)', fontsize=13, fontweight='bold', color='red')
ax4.grid(axis='y', alpha=0.3)

for i, (device, rev) in enumerate(zip(devices, revenue_per)):
    ax4.text(i, rev + 0.1, f'${rev:.2f}', ha='center', fontweight='bold', fontsize=10)

# Add annotation for the gap
ax4.annotate('', xy=(0, revenue_per[0]), xytext=(1, revenue_per[1]),
            arrowprops=dict(arrowstyle='<->', color='red', lw=2))
ax4.text(0.5, (revenue_per[0] + revenue_per[1])/2 + 0.3, 'Gap: 9.3x', 
         ha='center', fontweight='bold', fontsize=11, color='red',
         bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

plt.tight_layout()
plt.savefig(VIZ_DIR / "04_device_performance.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 04_device_performance.png")
plt.close()

# ============================================================================
# VISUALIZATION 5: TOP TRAFFIC SOURCES
# ============================================================================
print("6. Creating Top Traffic Sources Chart...")

# Get top 10 sources
source_top10 = source_df.head(10).copy()
source_top10['Source_Medium'] = source_top10['Source'] + '\n(' + source_top10['Medium'] + ')'

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Top sources by revenue
source_revenue = source_top10.sort_values('Total_Revenue_$', ascending=True)
ax1.barh(source_revenue['Source_Medium'], source_revenue['Total_Revenue_$'], 
         color='#2E86AB', alpha=0.8, edgecolor='black')
ax1.set_xlabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Top 10 Sources by Revenue', fontsize=13, fontweight='bold')
ax1.grid(axis='x', alpha=0.3)

# Top sources by visitors
source_visitors = source_top10.sort_values('Visitors', ascending=True)
ax2.barh(source_visitors['Source_Medium'], source_visitors['Visitors'], 
         color='#A23B72', alpha=0.8, edgecolor='black')
ax2.set_xlabel('Number of Visitors', fontsize=11, fontweight='bold')
ax2.set_title('Top 10 Sources by Traffic Volume', fontsize=13, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

# Bounce rate by source
source_bounce = source_top10.sort_values('Bounce_Rate_%', ascending=True)
colors_bounce_source = ['#2ECC71' if x < 40 else '#F39C12' if x < 50 else '#E74C3C' 
                        for x in source_bounce['Bounce_Rate_%']]
ax3.barh(source_bounce['Source_Medium'], source_bounce['Bounce_Rate_%'], 
         color=colors_bounce_source, alpha=0.8, edgecolor='black')
ax3.set_xlabel('Bounce Rate (%)', fontsize=11, fontweight='bold')
ax3.set_title('Top 10 Sources: Bounce Rate (Lower is Better)', fontsize=13, fontweight='bold')
ax3.axvline(50, color='red', linestyle='--', alpha=0.5, label='50% Average')
ax3.legend()
ax3.grid(axis='x', alpha=0.3)

# Conversion rate by source
source_conv = source_top10.sort_values('Conv_Rate_%', ascending=True)
colors_conv_source = ['#2ECC71' if x > 0.5 else '#F39C12' if x > 0.1 else '#E74C3C' 
                      for x in source_conv['Conv_Rate_%']]
ax4.barh(source_conv['Source_Medium'], source_conv['Conv_Rate_%'], 
         color=colors_conv_source, alpha=0.8, edgecolor='black')
ax4.set_xlabel('Conversion Rate (%)', fontsize=11, fontweight='bold')
ax4.set_title('Top 10 Sources: Conversion Rate (Higher is Better)', fontsize=13, fontweight='bold')
ax4.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "05_top_sources.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 05_top_sources.png")
plt.close()

# ============================================================================
# VISUALIZATION 6: GEOGRAPHIC ANALYSIS
# ============================================================================
print("7. Creating Geographic Analysis Chart...")

# Get top 10 countries
geo_top10 = geo_df.head(10).copy()

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Revenue by country
geo_revenue = geo_top10.sort_values('Total_Revenue_$', ascending=True)
ax1.barh(geo_revenue['Country'], geo_revenue['Total_Revenue_$'], 
         color='#2E86AB', alpha=0.8, edgecolor='black')
ax1.set_xlabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Top 10 Countries by Revenue', fontsize=13, fontweight='bold')
ax1.grid(axis='x', alpha=0.3)

# Visitors by country
geo_visitors = geo_top10.sort_values('Visitors', ascending=True)
ax2.barh(geo_visitors['Country'], geo_visitors['Visitors'], 
         color='#A23B72', alpha=0.8, edgecolor='black')
ax2.set_xlabel('Number of Visitors', fontsize=11, fontweight='bold')
ax2.set_title('Top 10 Countries by Traffic Volume', fontsize=13, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

# Revenue per visitor by country
geo_efficiency = geo_top10.sort_values('Avg_Revenue_$', ascending=True)
ax3.barh(geo_efficiency['Country'], geo_efficiency['Avg_Revenue_$'], 
         color='#F18F01', alpha=0.8, edgecolor='black')
ax3.set_xlabel('Average Revenue per Visitor ($)', fontsize=11, fontweight='bold')
ax3.set_title('Geographic Efficiency (Revenue per Visitor)', fontsize=13, fontweight='bold')
ax3.grid(axis='x', alpha=0.3)

# Conversion rate by country
geo_conv = geo_top10.sort_values('Conv_Rate_%', ascending=True)
colors_geo_conv = ['#2ECC71' if x > 0.5 else '#F39C12' if x > 0.1 else '#E74C3C' 
                   for x in geo_conv['Conv_Rate_%']]
ax4.barh(geo_conv['Country'], geo_conv['Conv_Rate_%'], 
         color=colors_geo_conv, alpha=0.8, edgecolor='black')
ax4.set_xlabel('Conversion Rate (%)', fontsize=11, fontweight='bold')
ax4.set_title('Geographic Conversion Rates', fontsize=13, fontweight='bold')
ax4.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig(VIZ_DIR / "06_geographic_analysis.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 06_geographic_analysis.png")
plt.close()

# ============================================================================
# VISUALIZATION 7: KEY METRICS DASHBOARD
# ============================================================================
print("8. Creating Key Metrics Dashboard...")

fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)

# KPI boxes
kpi_data = [
    ('Total Visitors', f'{int(funnel_df.loc[0, "Count"]):,}', '#2E86AB'),
    ('Total Customers', f'{int(funnel_df.loc[3, "Count"]):,}', '#2ECC71'),
    ('Conversion Rate', f'{funnel_df.loc[3, "Conversion_Rate_%"]:.2f}%', '#F18F01'),
    ('Visitor → Lead', f'{funnel_df.loc[1, "Conversion_Rate_%"]:.1f}%', '#A23B72'),
    ('Active → Customer', f'{funnel_df.loc[3, "Conversion_Rate_%"]:.1f}%', '#C73E1D'),
    ('Avg. Order Value', f'$133.56', '#27AE60'),
    ('Total Revenue', f'$1,539,071', '#3498DB'),
    ('Mobile Rev/Visitor', f'$0.24', '#E74C3C'),
    ('Desktop Rev/Visitor', f'$2.23', '#27AE60'),
]

positions = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]

for idx, (pos, (label, value, color)) in enumerate(zip(positions, kpi_data)):
    ax = fig.add_subplot(gs[pos[0], pos[1]])
    ax.text(0.5, 0.65, label, ha='center', va='center', fontsize=12, fontweight='bold')
    ax.text(0.5, 0.25, value, ha='center', va='center', fontsize=18, fontweight='bold', color=color)
    
    # Add background color
    rect = plt.Rectangle((0, 0), 1, 1, facecolor=color, alpha=0.15, zorder=0, transform=ax.transAxes)
    ax.add_patch(rect)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

fig.suptitle('Marketing Funnel - Key Metrics Dashboard', fontsize=18, fontweight='bold', y=0.98)
plt.savefig(VIZ_DIR / "07_kpi_dashboard.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 07_kpi_dashboard.png")
plt.close()

# ============================================================================
# VISUALIZATION 8: OPPORTUNITIES & CRITICAL ISSUES
# ============================================================================
print("9. Creating Opportunities Chart...")

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Issue 1: Bounce rate distribution
stages_bounce = ['Visitor\nBounce', 'Engaged→Active\nDrop', 'Active→\nCustomer\nDrop']
bounce_values = [452622, 132084, 307432]
bounce_colors = ['#E74C3C', '#E67E22', '#D32F2F']

ax1.bar(stages_bounce, bounce_values, color=bounce_colors, alpha=0.8, edgecolor='black', linewidth=2)
ax1.set_ylabel('Number of Users Lost', fontsize=11, fontweight='bold')
ax1.set_title('Critical Drop-Off Points (Users Lost)', fontsize=13, fontweight='bold', color='darkred')
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x/1000)}K'))
ax1.grid(axis='y', alpha=0.3)

for i, v in enumerate(bounce_values):
    ax1.text(i, v + 10000, f'{v:,}', ha='center', fontweight='bold', fontsize=10)

# Issue 2: Mobile gap visualization
devices_gap = ['Desktop', 'Mobile']
revenue_gap = [2.23, 0.24]
colors_gap = ['#27AE60', '#E74C3C']

bars = ax2.bar(devices_gap, revenue_gap, color=colors_gap, alpha=0.8, edgecolor='black', linewidth=2)
ax2.set_ylabel('Revenue per Visitor ($)', fontsize=11, fontweight='bold')
ax2.set_title('The Mobile Revenue Crisis (9.3x Gap!)', fontsize=13, fontweight='bold', color='darkred')
ax2.set_ylim(0, 2.5)
ax2.grid(axis='y', alpha=0.3)

for i, v in enumerate(revenue_gap):
    ax2.text(i, v + 0.1, f'${v:.2f}', ha='center', fontweight='bold', fontsize=12)

# Add gap indicator
ax2.annotate('', xy=(0, 2.23), xytext=(1, 0.24),
            arrowprops=dict(arrowstyle='<->', color='red', lw=3))
ax2.text(0.5, 1.3, '9.3x\nGap!', ha='center', fontweight='bold', fontsize=14, color='red',
         bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.9))

# Opportunity 1: Geographic disparity
geo_opportunity = ['USA', 'Rest of World']
traffic_opp = [40, 60]
revenue_opp = [94, 6]
colors_opp = ['#2E86AB', '#95A5A6']

x_opp = np.arange(len(geo_opportunity))
width = 0.35

ax3.bar(x_opp - width/2, traffic_opp, width, label='% of Traffic', color=colors_opp[0], alpha=0.8, edgecolor='black')
ax3.bar(x_opp + width/2, revenue_opp, width, label='% of Revenue', color=colors_opp[1], alpha=0.8, edgecolor='black')

ax3.set_ylabel('Percentage (%)', fontsize=11, fontweight='bold')
ax3.set_title('Geographic Opportunity (60% traffic, 6% revenue)', fontsize=13, fontweight='bold', color='darkgreen')
ax3.set_xticks(x_opp)
ax3.set_xticklabels(geo_opportunity)
ax3.legend(fontsize=10)
ax3.grid(axis='y', alpha=0.3)
ax3.set_ylim(0, 105)

# ROI Opportunity
initiatives = ['Landing Page\nOptimization', 'Mobile\nCheckout', 'Trust\nSignals', 'Cart\nAbandonment']
roi_values = [65, 25, 75, 30]  # Average ROI in 30 days
colors_roi = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

bars = ax4.bar(initiatives, roi_values, color=colors_roi, alpha=0.8, edgecolor='black', linewidth=2)
ax4.set_ylabel('Return on Investment (x)', fontsize=11, fontweight='bold')
ax4.set_title('Quick Win ROI Potential (30 Days)', fontsize=13, fontweight='bold', color='darkgreen')
ax4.grid(axis='y', alpha=0.3)
ax4.set_ylim(0, 90)
ax4.axhline(20, color='green', linestyle='--', alpha=0.5, label='20x threshold')

for i, v in enumerate(roi_values):
    ax4.text(i, v + 2, f'{v}x', ha='center', fontweight='bold', fontsize=11)

ax4.legend(fontsize=10)

plt.tight_layout()
plt.savefig(VIZ_DIR / "08_opportunities.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 08_opportunities.png")
plt.close()

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("✓ ALL VISUALIZATIONS GENERATED SUCCESSFULLY")
print("=" * 80)
print(f"\nAll files saved to: {VIZ_DIR}/")
print("\nGenerated visualizations:")
print("  1. 01_funnel_chart.png - Main funnel conversion visualization")
print("  2. 02_conversion_rates.png - Conversion and drop-off rates")
print("  3. 03_channel_performance.png - 4-chart channel analysis")
print("  4. 04_device_performance.png - Desktop vs Mobile comparison")
print("  5. 05_top_sources.png - Top 10 traffic sources analysis")
print("  6. 06_geographic_analysis.png - Country-by-country breakdown")
print("  7. 07_kpi_dashboard.png - Key metrics overview")
print("  8. 08_opportunities.png - Critical issues and quick win ROI")

print("\n💡 Tip: Open these visualizations in sequence for a complete presentation!")
print("   Perfect for stakeholder meetings and decision-making.")
print("\n" + "=" * 80)
