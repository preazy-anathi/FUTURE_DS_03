"""
Create an Interactive HTML Dashboard
Combines all visualizations and data into a single interactive report
"""

import pandas as pd
import base64
from pathlib import Path

# Paths
OUTPUT_DIR = Path(r"C:\Users\user\Downloads\data internship\funnel_analysis_output")
VIZ_DIR = OUTPUT_DIR / "visualizations"

# Load data
funnel_df = pd.read_csv(OUTPUT_DIR / "01_funnel_summary.csv")
channel_df = pd.read_csv(OUTPUT_DIR / "02_channel_analysis.csv")
device_df = pd.read_csv(OUTPUT_DIR / "03_device_analysis.csv")
source_df = pd.read_csv(OUTPUT_DIR / "04_source_analysis.csv")
geo_df = pd.read_csv(OUTPUT_DIR / "05_geographic_analysis.csv")

def image_to_base64(image_path):
    """Convert image to base64 for embedding"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()

# Convert all images to base64
img_funnel = image_to_base64(VIZ_DIR / "01_funnel_chart.png")
img_conv = image_to_base64(VIZ_DIR / "02_conversion_rates.png")
img_channel = image_to_base64(VIZ_DIR / "03_channel_performance.png")
img_device = image_to_base64(VIZ_DIR / "04_device_performance.png")
img_sources = image_to_base64(VIZ_DIR / "05_top_sources.png")
img_geo = image_to_base64(VIZ_DIR / "06_geographic_analysis.png")
img_kpi = image_to_base64(VIZ_DIR / "07_kpi_dashboard.png")
img_opp = image_to_base64(VIZ_DIR / "08_opportunities.png")

# Create HTML
html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Marketing Funnel Analysis Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2E86AB 0%, #A23B72 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.95;
        }}
        
        .nav {{
            background: #f8f9fa;
            padding: 20px 40px;
            border-bottom: 2px solid #e9ecef;
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
        }}
        
        .nav button {{
            padding: 10px 20px;
            border: none;
            background: #2E86AB;
            color: white;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1em;
            font-weight: 600;
            transition: all 0.3s ease;
        }}
        
        .nav button:hover {{
            background: #A23B72;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }}
        
        .nav button.active {{
            background: #F18F01;
            box-shadow: 0 5px 15px rgba(241,143,1,0.4);
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            display: none;
            animation: fadeIn 0.5s ease-in;
        }}
        
        .section.active {{
            display: block;
        }}
        
        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        
        .section h2 {{
            font-size: 2em;
            color: #2E86AB;
            margin-bottom: 20px;
            border-bottom: 3px solid #F18F01;
            padding-bottom: 10px;
        }}
        
        .section h3 {{
            font-size: 1.5em;
            color: #A23B72;
            margin-top: 30px;
            margin-bottom: 15px;
        }}
        
        .chart-container {{
            text-align: center;
            margin: 30px 0;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .chart-container img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }}
        
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .kpi-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            transition: transform 0.3s ease;
        }}
        
        .kpi-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        }}
        
        .kpi-card .label {{
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 10px;
        }}
        
        .kpi-card .value {{
            font-size: 2em;
            font-weight: bold;
        }}
        
        .highlight {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        
        .highlight.critical {{
            background: #f8d7da;
            border-left-color: #dc3545;
        }}
        
        .highlight.success {{
            background: #d4edda;
            border-left-color: #28a745;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-radius: 8px;
            overflow: hidden;
        }}
        
        table th {{
            background: #2E86AB;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        table td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        table tr:hover {{
            background: #f8f9fa;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px 40px;
            text-align: center;
            color: #666;
            border-top: 2px solid #e9ecef;
        }}
        
        .alert {{
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
            font-weight: 500;
        }}
        
        .alert-danger {{
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }}
        
        .alert-success {{
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        
        .alert-warning {{
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .nav {{
                flex-direction: column;
            }}
            
            .nav button {{
                width: 100%;
            }}
            
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>📊 Marketing Funnel Analysis Dashboard</h1>
            <p>Google Analytics Customer Revenue Prediction - Comprehensive Analysis</p>
        </div>
        
        <!-- Navigation -->
        <div class="nav">
            <button onclick="showSection('overview', this)" class="active">Overview</button>
            <button onclick="showSection('funnel', this)">Funnel</button>
            <button onclick="showSection('channels', this)">Channels</button>
            <button onclick="showSection('devices', this)">Devices</button>
            <button onclick="showSection('sources', this)">Sources</button>
            <button onclick="showSection('geography', this)">Geography</button>
            <button onclick="showSection('opportunities', this)">Opportunities</button>
        </div>
        
        <!-- Content -->
        <div class="content">
            
            <!-- SECTION 1: OVERVIEW -->
            <div id="overview" class="section active">
                <h2>📈 Executive Overview</h2>
                
                <div class="kpi-grid">
                    <div class="kpi-card">
                        <div class="label">Total Visitors</div>
                        <div class="value">903,653</div>
                    </div>
                    <div class="kpi-card">
                        <div class="label">Total Customers</div>
                        <div class="value">11,515</div>
                    </div>
                    <div class="kpi-card">
                        <div class="label">Conversion Rate</div>
                        <div class="value">1.27%</div>
                    </div>
                    <div class="kpi-card">
                        <div class="label">Total Revenue</div>
                        <div class="value">$1.54M</div>
                    </div>
                </div>
                
                <h3>🎯 Key Metrics</h3>
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_kpi}" alt="KPI Dashboard">
                </div>
                
                <h3>🚨 Critical Issues</h3>
                <div class="alert alert-danger">
                    <strong>Issue #1: Landing Page Bounce (50%)</strong><br>
                    Losing 452,622 visitors before engagement. Quick fix can recover 45%+ more leads.
                </div>
                
                <div class="alert alert-danger">
                    <strong>Issue #2: Mobile Crisis (9.3x gap)</strong><br>
                    Mobile generates $0.24/visitor vs Desktop $2.23. Mobile is 25% of traffic but 3% of revenue.
                </div>
                
                <div class="alert alert-warning">
                    <strong>Issue #3: Checkout Abandonment (96.4%)</strong><br>
                    Only 3.6% of active leads convert. Trust issues and checkout friction are major factors.
                </div>
                
                <h3>✅ Quick Wins (30 Days)</h3>
                <div class="alert alert-success">
                    <strong>Potential Revenue Impact: $1.5M - $2.5M</strong><br>
                    Investment: $80K | ROI: 20-30x<br>
                    Landing page testing + Mobile optimization + Trust signals + Cart recovery
                </div>
                
            </div>
            
            <!-- SECTION 2: FUNNEL -->
            <div id="funnel" class="section">
                <h2>🎯 Conversion Funnel</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_funnel}" alt="Funnel Chart">
                </div>
                
                <h3>Funnel Stages</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Stage</th>
                            <th>Count</th>
                            <th>Conversion %</th>
                            <th>Drop-Off %</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>Visitor</strong></td>
                            <td>{int(funnel_df.iloc[0]['Count']):,}</td>
                            <td>100%</td>
                            <td>0%</td>
                        </tr>
                        <tr>
                            <td><strong>Engaged Lead</strong></td>
                            <td>{int(funnel_df.iloc[1]['Count']):,}</td>
                            <td>{funnel_df.iloc[1]['Conversion_Rate_%']:.1f}%</td>
                            <td>{funnel_df.iloc[1]['Drop_Off_%']:.1f}%</td>
                        </tr>
                        <tr>
                            <td><strong>Active Lead</strong></td>
                            <td>{int(funnel_df.iloc[2]['Count']):,}</td>
                            <td>{funnel_df.iloc[2]['Conversion_Rate_%']:.1f}%</td>
                            <td>{funnel_df.iloc[2]['Drop_Off_%']:.1f}%</td>
                        </tr>
                        <tr>
                            <td><strong>Customer</strong></td>
                            <td>{int(funnel_df.iloc[3]['Count']):,}</td>
                            <td>{funnel_df.iloc[3]['Conversion_Rate_%']:.1f}%</td>
                            <td>{funnel_df.iloc[3]['Drop_Off_%']:.1f}%</td>
                        </tr>
                    </tbody>
                </table>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_conv}" alt="Conversion Rates">
                </div>
                
                <h3>💡 Insights</h3>
                <div class="highlight critical">
                    <strong>50% Bounce at Entry:</strong> Nearly half of all visitors leave without engaging. This is the biggest opportunity.
                </div>
                <div class="highlight critical">
                    <strong>96.4% Checkout Dropout:</strong> Even highly engaged users rarely purchase. Indicates checkout friction or trust issues.
                </div>
            </div>
            
            <!-- SECTION 3: CHANNELS -->
            <div id="channels" class="section">
                <h2>📢 Channel Performance</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_channel}" alt="Channel Performance">
                </div>
                
                <h3>Channel Rankings</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Channel</th>
                            <th>Visitors</th>
                            <th>Revenue</th>
                            <th>Avg/Visitor</th>
                            <th>Bounce %</th>
                        </tr>
                    </thead>
                    <tbody>
"""

# Add channel data
top_channels = channel_df.sort_values('Total_Revenue_$', ascending=False)
for idx, row in top_channels.iterrows():
    html_content += f"""
                        <tr>
                            <td><strong>{row['Channel']}</strong></td>
                            <td>{int(row['Visitors']):,}</td>
                            <td>${row['Total_Revenue_$']:,.0f}</td>
                            <td>${row['Avg_Revenue_$']:.2f}</td>
                            <td>{row['Bounce_Rate_%']:.1f}%</td>
                        </tr>
"""

html_content += """
                    </tbody>
                </table>
                
                <div class="highlight success">
                    <strong>⭐ Top Performer: Referral</strong><br>
                    Lowest bounce rate (26%) and highest revenue per visitor ($6.21). 
                    This channel should be expanded and replicated.
                </div>
                
                <div class="highlight critical">
                    <strong>⚠️ Problem: Social Media</strong><br>
                    65% bounce rate, 226K visitors but only $4,917 revenue. Needs optimization or budget reallocation.
                </div>
            </div>
            
            <!-- SECTION 4: DEVICES -->
            <div id="devices" class="section">
                <h2>📱 Device Performance</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_device}" alt="Device Performance">
                </div>
                
                <h3>Device Breakdown</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Device</th>
                            <th>Visitors</th>
                            <th>% Traffic</th>
                            <th>Revenue</th>
                            <th>$/Visitor</th>
                            <th>Bounce %</th>
                        </tr>
                    </thead>
                    <tbody>
"""

for idx, row in device_df.iterrows():
    pct = (row['Visitors'] / device_df['Visitors'].sum() * 100)
    html_content += f"""
                        <tr>
                            <td><strong>{row['Device'].capitalize()}</strong></td>
                            <td>{int(row['Visitors']):,}</td>
                            <td>{pct:.1f}%</td>
                            <td>${row['Total_Revenue_$']:,.0f}</td>
                            <td>${row['Avg_Revenue_$']:.2f}</td>
                            <td>{row['Bounce_Rate_%']:.1f}%</td>
                        </tr>
"""

html_content += """
                    </tbody>
                </table>
                
                <div class="alert alert-danger">
                    <strong>🚨 THE MOBILE REVENUE CRISIS</strong><br>
                    <ul>
                        <li>Desktop: $2.23/visitor | Mobile: $0.24/visitor</li>
                        <li><strong>9.3x revenue gap!</strong></li>
                        <li>Mobile is 25% of traffic but only 3% of revenue</li>
                        <li><strong>If fixed: +$740K annual revenue potential</strong></li>
                    </ul>
                </div>
                
                <h3>Root Causes</h3>
                <ul>
                    <li>Poor mobile checkout experience</li>
                    <li>Missing payment options (Apple Pay, Google Pay)</li>
                    <li>Form friction on mobile devices</li>
                    <li>Slow loading on mobile networks</li>
                </ul>
                
                <h3>Quick Fixes (2-3 weeks)</h3>
                <ul>
                    <li>Simplify mobile checkout to max 3 steps</li>
                    <li>Add Apple Pay and Google Pay</li>
                    <li>Implement one-click checkout</li>
                    <li>Enable guest checkout by default</li>
                    <li>Optimize for mobile load speed</li>
                </ul>
            </div>
            
            <!-- SECTION 5: SOURCES -->
            <div id="sources" class="section">
                <h2>🔗 Traffic Sources</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_sources}" alt="Top Sources">
                </div>
                
                <h3>Top 10 Traffic Sources</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Source</th>
                            <th>Medium</th>
                            <th>Visitors</th>
                            <th>Revenue</th>
                            <th>Bounce %</th>
                            <th>Conv %</th>
                        </tr>
                    </thead>
                    <tbody>
"""

top_sources = source_df.head(10)
for idx, row in top_sources.iterrows():
    html_content += f"""
                        <tr>
                            <td>{row['Source']}</td>
                            <td>{row['Medium']}</td>
                            <td>{int(row['Visitors']):,}</td>
                            <td>${row['Total_Revenue_$']:,.0f}</td>
                            <td>{row['Bounce_Rate_%']:.1f}%</td>
                            <td>{row['Conv_Rate_%']:.2f}%</td>
                        </tr>
"""

html_content += """
                    </tbody>
                </table>
            </div>
            
            <!-- SECTION 6: GEOGRAPHY -->
            <div id="geography" class="section">
                <h2>🌍 Geographic Analysis</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_geo}" alt="Geographic Analysis">
                </div>
                
                <h3>Top 10 Countries</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Country</th>
                            <th>Visitors</th>
                            <th>% Traffic</th>
                            <th>Revenue</th>
                            <th>$/Visitor</th>
                            <th>Conv %</th>
                        </tr>
                    </thead>
                    <tbody>
"""

top_geo = geo_df.head(10)
total_traffic = geo_df['Visitors'].sum()
for idx, row in top_geo.iterrows():
    pct = (row['Visitors'] / total_traffic * 100)
    html_content += f"""
                        <tr>
                            <td><strong>{row['Country']}</strong></td>
                            <td>{int(row['Visitors']):,}</td>
                            <td>{pct:.1f}%</td>
                            <td>${row['Total_Revenue_$']:,.0f}</td>
                            <td>${row['Avg_Revenue_$']:.2f}</td>
                            <td>{row['Conv_Rate_%']:.2f}%</td>
                        </tr>
"""

html_content += """
                    </tbody>
                </table>
                
                <div class="alert alert-warning">
                    <strong>🌐 Geographic Concentration Risk</strong><br>
                    <ul>
                        <li>USA: 40% of traffic, 94% of revenue</li>
                        <li>Rest of World: 60% of traffic, 6% of revenue</li>
                        <li><strong>HUGE untapped opportunity in international markets</strong></li>
                    </ul>
                </div>
                
                <h3>Expansion Strategy</h3>
                <ul>
                    <li>Localize content for top 5 countries</li>
                    <li>Add local payment methods</li>
                    <li>Address trust/security concerns in low-performing regions</li>
                    <li>Currency support and pricing optimization</li>
                </ul>
            </div>
            
            <!-- SECTION 7: OPPORTUNITIES -->
            <div id="opportunities" class="section">
                <h2>💡 Optimization Opportunities</h2>
                
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_opp}" alt="Opportunities">
                </div>
                
                <h3>🚀 Quick Win Initiatives (30 Days)</h3>
                
                <div class="highlight success">
                    <strong>1. Landing Page A/B Testing</strong><br>
                    <strong>Investment:</strong> $10K | <strong>ROI:</strong> 50-80x<br>
                    <strong>Impact:</strong> Reduce bounce from 50% to 45% = +90K leads<br>
                    <strong>Timeline:</strong> 30 days
                </div>
                
                <div class="highlight success">
                    <strong>2. Mobile Checkout Optimization</strong><br>
                    <strong>Investment:</strong> $50K | <strong>ROI:</strong> 10-25x<br>
                    <strong>Impact:</strong> Increase mobile revenue $0.24 → $0.40 = +$400K/year<br>
                    <strong>Timeline:</strong> 30 days
                </div>
                
                <div class="highlight success">
                    <strong>3. Trust Signal Implementation</strong><br>
                    <strong>Investment:</strong> $5K | <strong>ROI:</strong> 80-120x<br>
                    <strong>Impact:</strong> Improve checkout conversion + 20% = +300-600K revenue<br>
                    <strong>Timeline:</strong> 15 days
                </div>
                
                <div class="highlight success">
                    <strong>4. Cart Abandonment Recovery</strong><br>
                    <strong>Investment:</strong> $15K | <strong>ROI:</strong> 20-40x<br>
                    <strong>Impact:</strong> Recover 10% abandoned carts = +$300-500K revenue<br>
                    <strong>Timeline:</strong> 15 days
                </div>
                
                <h3>📊 Financial Projections</h3>
                
                <table>
                    <thead>
                        <tr>
                            <th>Scenario</th>
                            <th>Improvement</th>
                            <th>Timeline</th>
                            <th>Revenue Impact</th>
                            <th>Investment</th>
                            <th>ROI</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>Conservative</strong></td>
                            <td>15%</td>
                            <td>90 days</td>
                            <td>+$2.77M</td>
                            <td>$150K</td>
                            <td>18.5x</td>
                        </tr>
                        <tr>
                            <td><strong>Moderate</strong></td>
                            <td>35%</td>
                            <td>90 days</td>
                            <td>+$6.47M</td>
                            <td>$300K</td>
                            <td>21.6x</td>
                        </tr>
                        <tr>
                            <td><strong>Aggressive</strong></td>
                            <td>70%</td>
                            <td>12 months</td>
                            <td>+$12.95M</td>
                            <td>$500K</td>
                            <td>25.9x</td>
                        </tr>
                    </tbody>
                </table>
                
            </div>
            
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p>Marketing Funnel Analysis Dashboard | 903,653 Sessions Analyzed | $1.54M Revenue Tracked</p>
            <p>Generated: April 2026 | Data Source: Google Analytics Customer Revenue Prediction</p>
        </div>
    </div>
    
    <script>
        function showSection(sectionId, button) {{
            // Hide all sections
            const sections = document.querySelectorAll('.section');
            sections.forEach(section => section.classList.remove('active'));
            
            // Remove active class from all buttons
            const buttons = document.querySelectorAll('.nav button');
            buttons.forEach(btn => btn.classList.remove('active'));
            
            // Show selected section and highlight button
            document.getElementById(sectionId).classList.add('active');
            button.classList.add('active');
            
            // Scroll to top
            window.scrollTo(0, 0);
        }}
    </script>
</body>
</html>
"""

# Save HTML
output_file = OUTPUT_DIR / "dashboard.html"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"✓ Interactive dashboard created: {output_file}")
print("\n💡 Open this file in any web browser to view the complete dashboard!")
