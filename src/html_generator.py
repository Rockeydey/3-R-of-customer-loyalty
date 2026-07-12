"""

Updated: 2026-07-12

"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

# ============================================
# PART 3: HTML DASHBOARD GENERATOR
# ============================================

def generate_html_dashboard(customers_df, transactions_df, results_df, analytics_engine):
    """Create an interactive HTML dashboard from 3R analysis"""
    
    # Calculate key metrics for dashboard
    total_customers = len(customers_df)
    total_revenue = results_df['total_spend'].sum()
    avg_loyalty = results_df['loyalty_score'].mean()
    
    # Segment breakdown
    segment_counts = customers_df['segment'].value_counts().to_dict()
    
    # Top customers
    top_customers = results_df.nlargest(5, 'loyalty_score')[['customer_id', 'segment', 'loyalty_score', 'clv', 'recognition_tier']]
    
    # 3R Distribution
    rewards_bins = [0, 20, 40, 60, 80, 100]
    rewards_dist = pd.cut(results_df['rewards_score'], bins=rewards_bins).value_counts().sort_index().tolist()
    
    relevance_dist = pd.cut(results_df['relevance_score'], bins=rewards_bins).value_counts().sort_index().tolist()
    recognition_dist = pd.cut(results_df['recognition_score'], bins=rewards_bins).value_counts().sort_index().tolist()
    
    # Category performance
    category_performance = transactions_df.groupby('category')['amount'].sum().sort_values(ascending=False).head(5).to_dict()
    
    # Loyalty tier breakdown
    tier_counts = results_df['recognition_tier'].value_counts().to_dict()
    
    # Generate HTML - FIXED VERSION
    html = f'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3R Loyalty Analytics Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fb; padding: 20px; }}
        .dashboard {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 15px; margin-bottom: 30px; }}
        .header h1 {{ font-size: 2.5rem; margin-bottom: 5px; }}
        .header p {{ opacity: 0.9; font-size: 1.1rem; }}
        .badge {{ display: inline-block; background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 20px; font-size: 0.9rem; margin-top: 10px; }}
        
        .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .card {{ background: white; padding: 25px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); text-align: center; }}
        .card .number {{ font-size: 2.2rem; font-weight: bold; color: #333; }}
        .card .label {{ color: #888; font-size: 0.95rem; margin-top: 5px; }}
        .card.rewards .number {{ color: #f39c12; }}
        .card.relevance .number {{ color: #3498db; }}
        .card.recognition .number {{ color: #e74c3c; }}
        .card.loyalty .number {{ color: #2ecc71; }}
        
        .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 25px; margin-bottom: 25px; }}
        .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 25px; margin-bottom: 25px; }}
        
        .widget {{ background: white; padding: 25px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }}
        .widget h3 {{ font-size: 1.1rem; color: #555; margin-bottom: 15px; border-bottom: 2px solid #f0f0f0; padding-bottom: 10px; }}
        .widget .chart-container {{ position: relative; height: 220px; }}
        
        .table-widget {{ overflow-x: auto; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
        th {{ background: #f8f9fa; text-align: left; padding: 12px 15px; font-weight: 600; color: #555; }}
        td {{ padding: 10px 15px; border-bottom: 1px solid #f0f0f0; }}
        .tier-badge {{ display: inline-block; padding: 3px 12px; border-radius: 12px; font-size: 0.8rem; font-weight: 600; }}
        .tier-Diamond {{ background: #e8d5f5; color: #6c3483; }}
        .tier-Platinum {{ background: #d4e6f1; color: #1a5276; }}
        .tier-Gold {{ background: #fdebd0; color: #935e38; }}
        .tier-Silver {{ background: #e5e7e9; color: #5d6d7e; }}
        .tier-Bronze {{ background: #fadbd8; color: #943126; }}
        
        .segment-badge {{ display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.75rem; font-weight: 600; background: #eaf2f8; color: #2c3e50; }}
        
        .footer {{ text-align: center; color: #999; font-size: 0.85rem; margin-top: 30px; padding-top: 20px; border-top: 1px solid #e0e0e0; }}
        .highlight {{ background: #fff8e1; padding: 15px; border-radius: 8px; border-left: 4px solid #f39c12; margin-top: 15px; }}
        .highlight strong {{ color: #e67e22; }}
        
        @media (max-width: 900px) {{ .grid-2, .grid-3 {{ grid-template-columns: 1fr; }} }}
    </style>
</head>
<body>
<div class="dashboard">

    <!-- HEADER -->
    <div class="header">
        <h1>✨ 3R Loyalty Analytics Dashboard</h1>
        <p>Rewards • Relevance • Recognition — Powered by Data</p>
        <div class="badge">🎯 {total_customers} Customers | 💰 ${total_revenue:,.0f} Total Revenue | 📈 Avg Loyalty Score: {avg_loyalty:.1f}%</div>
    </div>

    <!-- KPI CARDS -->
    <div class="cards">
        <div class="card rewards">
            <div class="number">{results_df['rewards_score'].mean():.1f}%</div>
            <div class="label">🎁 Rewards Score</div>
            <small style="color:#999;">Avg Redemption: {results_df['redemption_rate'].mean():.1f}%</small>
        </div>
        <div class="card relevance">
            <div class="number">{results_df['relevance_score'].mean():.1f}%</div>
            <div class="label">🎯 Relevance Score</div>
            <small style="color:#999;">{results_df['is_relevant_offer'].sum()} customers matched</small>
        </div>
        <div class="card recognition">
            <div class="number">{results_df['recognition_score'].mean():.1f}%</div>
            <div class="label">⭐ Recognition Score</div>
            <small style="color:#999;">{len(results_df[results_df['recognition_tier'] == 'Diamond'])} Diamonds</small>
        </div>
        <div class="card loyalty">
            <div class="number">{avg_loyalty:.1f}%</div>
            <div class="label">🏆 Overall Loyalty Score</div>
            <small style="color:#999;">Weighted average of 3Rs</small>
        </div>
    </div>

    <!-- CHARTS ROW 1: 3R Distribution -->
    <div class="grid-3">
        <div class="widget">
            <h3>🎁 Rewards Distribution</h3>
            <div class="chart-container"><canvas id="rewardsChart"></canvas></div>
        </div>
        <div class="widget">
            <h3>🎯 Relevance Distribution</h3>
            <div class="chart-container"><canvas id="relevanceChart"></canvas></div>
        </div>
        <div class="widget">
            <h3>⭐ Recognition Distribution</h3>
            <div class="chart-container"><canvas id="recognitionChart"></canvas></div>
        </div>
    </div>

    <!-- CHARTS ROW 2 -->
    <div class="grid-2">
        <div class="widget">
            <h3>📊 Customer Segments</h3>
            <div class="chart-container"><canvas id="segmentChart"></canvas></div>
        </div>
        <div class="widget">
            <h3>🏅 Recognition Tiers</h3>
            <div class="chart-container"><canvas id="tierChart"></canvas></div>
        </div>
    </div>

    <!-- TOP CUSTOMERS TABLE -->
    <div class="widget table-widget">
        <h3>🏆 Top 5 Most Loyal Customers</h3>
        <table>
            <thead>
                <tr><th>Customer</th><th>Segment</th><th>Recognition Tier</th><th>CLV ($)</th><th>Loyalty Score</th></tr>
            </thead>
            <tbody>
                {''.join(f'''
                <tr>
                    <td><strong>{row['customer_id']}</strong></td>
                    <td><span class="segment-badge">{row['segment']}</span></td>
                    <td><span class="tier-badge tier-{row['recognition_tier']}">{row['recognition_tier']}</span></td>
                    <td>${row['clv']:,.0f}</td>
                    <td>{row['loyalty_score']:.1f}%</td>
                </tr>
                ''' for _, row in top_customers.iterrows())}
            </tbody>
        </table>
    </div>

    <!-- INSIGHT HIGHLIGHT -->
    <div class="highlight">
        <strong>💡 3R Insight:</strong> 
        {results_df['rewards_score'].mean():.1f}% Rewards · {results_df['relevance_score'].mean():.1f}% Relevance · {results_df['recognition_score'].mean():.1f}% Recognition → 
        <strong>Overall Loyalty: {avg_loyalty:.1f}%</strong>
        <br>
        <span style="font-size:0.9rem; color:#666;">
            🎯 {results_df['is_relevant_offer'].sum()} customers receive relevant offers · 
            ⭐ {tier_counts.get('Diamond', 0)} Diamond members get VIP treatment
        </span>
    </div>

    <div class="footer">
        Built with 🐍 Python · 3R Loyalty Framework · Data processed: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    </div>

</div>

<script>
    // Chart.js configuration
    // FIXED: Object keys are now quoted strings
    var colors = {{
        "rewards": '#f39c12',
        "relevance": '#3498db',
        "recognition": '#e74c3c',
        "loyalty": '#2ecc71'
    }};
    var labels = ['0-20%', '20-40%', '40-60%', '60-80%', '80-100%'];
    
    // Rewards Chart
    new Chart(document.getElementById('rewardsChart'), {{
        type: 'bar',
        data: {{
            labels: labels,
            datasets: [{{
                data: {rewards_dist},
                backgroundColor: 'rgba(243, 156, 18, 0.7)',
                borderColor: '#f39c12',
                borderWidth: 1
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{ legend: {{ display: false }} }},
            scales: {{ y: {{ beginAtZero: true, grid: {{ display: false }} }}, x: {{ grid: {{ display: false }} }} }}
        }}
    }});

    // Relevance Chart
    new Chart(document.getElementById('relevanceChart'), {{
        type: 'bar',
        data: {{
            labels: labels,
            datasets: [{{
                data: {relevance_dist},
                backgroundColor: 'rgba(52, 152, 219, 0.7)',
                borderColor: '#3498db',
                borderWidth: 1
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{ legend: {{ display: false }} }},
            scales: {{ y: {{ beginAtZero: true, grid: {{ display: false }} }}, x: {{ grid: {{ display: false }} }} }}
        }}
    }});

    // Recognition Chart
    new Chart(document.getElementById('recognitionChart'), {{
        type: 'bar',
        data: {{
            labels: labels,
            datasets: [{{
                data: {recognition_dist},
                backgroundColor: 'rgba(231, 76, 60, 0.7)',
                borderColor: '#e74c3c',
                borderWidth: 1
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{ legend: {{ display: false }} }},
            scales: {{ y: {{ beginAtZero: true, grid: {{ display: false }} }}, x: {{ grid: {{ display: false }} }} }}
        }}
    }});

    // Segment Chart (Pie)
    new Chart(document.getElementById('segmentChart'), {{
        type: 'doughnut',
        data: {{
            labels: ['Bronze', 'Silver', 'Gold', 'Platinum'],
            datasets: [{{
                data: [{segment_counts.get('Bronze', 0)}, {segment_counts.get('Silver', 0)}, {segment_counts.get('Gold', 0)}, {segment_counts.get('Platinum', 0)}],
                backgroundColor: ['#cd7f32', '#c0c0c0', '#ffd700', '#e5e4e2'],
                borderWidth: 2
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{ legend: {{ position: 'bottom' }} }}
        }}
    }});

    // Recognition Tier Chart (Pie)
    new Chart(document.getElementById('tierChart'), {{
        type: 'doughnut',
        data: {{
            labels: ['Diamond', 'Platinum', 'Gold', 'Silver', 'Bronze'],
            datasets: [{{
                data: [{tier_counts.get('Diamond', 0)}, {tier_counts.get('Platinum', 0)}, {tier_counts.get('Gold', 0)}, {tier_counts.get('Silver', 0)}, {tier_counts.get('Bronze', 0)}],
                backgroundColor: ['#8e44ad', '#5dade2', '#f1c40f', '#bdc3c7', '#e67e22'],
                borderWidth: 2
            }}]
        }},
        options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{ legend: {{ position: 'bottom' }} }}
        }}
    }});
</script>
</body>
</html>
    '''
    
    return html


