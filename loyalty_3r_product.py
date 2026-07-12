import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

# ============================================
# PART 1: GENERATE DUMMY CUSTOMER DATA
# ============================================

def generate_dummy_data(n_customers=100):
    """Generate synthetic customer transaction data"""
    np.random.seed(42)
    
    # Customer segments
    segments = ['Bronze', 'Silver', 'Gold', 'Platinum']
    segment_weights = [0.40, 0.30, 0.20, 0.10]
    
    # Product categories
    categories = ['Electronics', 'Clothing', 'Groceries', 'Books', 'Home', 'Beauty']
    
    # Generate customer base
    customers = []
    for i in range(n_customers):
        segment = np.random.choice(segments, p=segment_weights)
        # Spending behavior varies by segment
        if segment == 'Platinum':
            avg_spend = np.random.uniform(150, 300)
            frequency = np.random.uniform(8, 15)
        elif segment == 'Gold':
            avg_spend = np.random.uniform(80, 180)
            frequency = np.random.uniform(5, 10)
        elif segment == 'Silver':
            avg_spend = np.random.uniform(40, 100)
            frequency = np.random.uniform(3, 7)
        else:  # Bronze
            avg_spend = np.random.uniform(15, 50)
            frequency = np.random.uniform(1, 4)
            
        customers.append({
            'customer_id': f'CUST{str(i+1).zfill(4)}',
            'segment': segment,
            'avg_spend': round(avg_spend, 2),
            'purchase_frequency': round(frequency, 1),
            'tenure_months': np.random.randint(1, 60),
            'preferred_category': np.random.choice(categories),
            'email_opted_in': np.random.choice([True, False], p=[0.7, 0.3])
        })
    
    df_customers = pd.DataFrame(customers)
    
    # Generate transactions for each customer
    transactions = []
    start_date = datetime.now() - timedelta(days=365)
    
    for _, customer in df_customers.iterrows():
        n_transactions = int(np.random.poisson(customer['purchase_frequency'] * 12))
        n_transactions = max(1, min(n_transactions, 50))
        
        for t in range(n_transactions):
            date = start_date + timedelta(days=np.random.randint(0, 365))
            amount = np.random.normal(customer['avg_spend'], customer['avg_spend'] * 0.3)
            amount = max(5, round(amount, 2))
            
            # Random category with preference bias
            if np.random.random() < 0.4:
                category = customer['preferred_category']
            else:
                category = np.random.choice(categories)
                
            transactions.append({
                'customer_id': customer['customer_id'],
                'transaction_date': date.strftime('%Y-%m-%d'),
                'amount': amount,
                'category': category,
                'items': np.random.randint(1, 6)
            })
    
    df_transactions = pd.DataFrame(transactions)
    return df_customers, df_transactions

# ============================================
# PART 2: 3R ANALYTICS ENGINE
# ============================================

class Loyalty3RAnalytics:
    """Core analytics engine for the 3Rs framework"""
    
    def __init__(self, customers_df, transactions_df):
        self.customers = customers_df.copy()
        self.transactions = transactions_df.copy()
        self.results = {}
        
    def analyze_rewards(self):
        """REWARDS: Transactional metrics"""
        # Total spend and points (assuming 1 point per $1 spent)
        self.transactions['points_earned'] = self.transactions['amount'].astype(int)
        
        # Customer-level reward metrics
        reward_metrics = self.transactions.groupby('customer_id').agg({
            'amount': ['sum', 'mean', 'count'],
            'points_earned': 'sum'
        }).reset_index()
        reward_metrics.columns = ['customer_id', 'total_spend', 'avg_order_value', 'order_count', 'total_points']
        
        # Redemption rate (assuming 20% of points are redeemed on average)
        reward_metrics['points_redeemed'] = (reward_metrics['total_points'] * np.random.uniform(0.15, 0.35, len(reward_metrics))).astype(int)
        reward_metrics['redemption_rate'] = (reward_metrics['points_redeemed'] / reward_metrics['total_points'] * 100).round(1)
        reward_metrics['redemption_rate'] = reward_metrics['redemption_rate'].fillna(0)
        
        # Reward value
        reward_metrics['reward_value'] = (reward_metrics['points_redeemed'] * 0.01).round(2)  # 1 cent per point
        
        self.results['rewards'] = reward_metrics
        return reward_metrics
    
    def analyze_relevance(self):
        """RELEVANCE: Personalization metrics"""
        # Category preference score
        category_counts = self.transactions.groupby(['customer_id', 'category']).size().reset_index(name='count')
        category_counts['preference_score'] = category_counts.groupby('customer_id')['count'].transform(lambda x: x / x.sum() * 100)
        
        # Most preferred category for each customer
        top_category = category_counts.loc[category_counts.groupby('customer_id')['preference_score'].idxmax()]
        top_category = top_category[['customer_id', 'category', 'preference_score']]
        top_category.columns = ['customer_id', 'top_category', 'category_match_score']
        
        # Purchase timing relevance (how recently they purchased)
        self.transactions['transaction_date'] = pd.to_datetime(self.transactions['transaction_date'])
        recency = self.transactions.groupby('customer_id')['transaction_date'].max().reset_index()
        recency['days_since_last_purchase'] = (datetime.now() - recency['transaction_date']).dt.days
        recency['relevance_score'] = 100 * np.exp(-recency['days_since_last_purchase'] / 30)  # Decay factor
        
        # Merge relevance metrics
        relevance_metrics = self.customers[['customer_id', 'preferred_category']].merge(
            top_category, on='customer_id', how='left'
        ).merge(
            recency[['customer_id', 'days_since_last_purchase', 'relevance_score']], 
            on='customer_id', how='left'
        )
        
        # Is our offer relevant? (match between preferred and actual top category)
        relevance_metrics['is_relevant_offer'] = (
            relevance_metrics['preferred_category'] == relevance_metrics['top_category']
        )
        relevance_metrics['category_match_score'] = relevance_metrics['category_match_score'].fillna(0)
        relevance_metrics['relevance_score'] = relevance_metrics['relevance_score'].fillna(0)
        
        self.results['relevance'] = relevance_metrics
        return relevance_metrics
    
    def analyze_recognition(self):
        """RECOGNITION: Emotional and VIP metrics"""
        # Calculate Customer Lifetime Value (CLV)
        reward_data = self.results.get('rewards')
        if reward_data is None:
            reward_data = self.analyze_rewards()
            
        # Simple CLV calculation: avg_order * frequency * average_tenure
        clv_data = self.customers.merge(
            reward_data[['customer_id', 'avg_order_value', 'order_count']], 
            on='customer_id', how='left'
        )
        clv_data['clv'] = (clv_data['avg_order_value'] * clv_data['order_count'] * (clv_data['tenure_months'] / 12)).round(2)
        clv_data['clv'] = clv_data['clv'].fillna(clv_data['avg_spend'] * 10)  # Fallback
        
        # Recognition tiers based on CLV
        conditions = [
            clv_data['clv'] >= 5000,
            clv_data['clv'] >= 2000,
            clv_data['clv'] >= 500,
            clv_data['clv'] < 500
        ]
        choices = ['Diamond', 'Platinum', 'Gold', 'Silver']
        clv_data['recognition_tier'] = np.select(conditions, choices, default='Bronze')
        
        # Recognition benefits
        benefits_map = {
            'Diamond': ['VIP Support', 'Free Shipping', 'Early Access', 'Birthday Bonus', 'Exclusive Events'],
            'Platinum': ['VIP Support', 'Free Shipping', 'Early Access', 'Birthday Bonus'],
            'Gold': ['Free Shipping', 'Early Access', 'Birthday Bonus'],
            'Silver': ['Free Shipping', 'Birthday Bonus'],
            'Bronze': ['Birthday Bonus']
        }
        clv_data['benefits'] = clv_data['recognition_tier'].map(benefits_map)
        
        # Recognition score (how well we're recognizing them)
        clv_data['recognition_score'] = np.where(
            clv_data['recognition_tier'] == clv_data['segment'], 
            100,  # Perfect match
            np.where(
                (clv_data['recognition_tier'] == 'Diamond') | (clv_data['recognition_tier'] == 'Platinum'),
                80,
                50
            )
        )
        
        self.results['recognition'] = clv_data
        return clv_data
    
    def run_full_analysis(self):
        """Execute all 3R analyses"""
        print("🔄 Running 3R Analytics Engine...")
        print(f"📊 Processing {len(self.customers)} customers and {len(self.transactions)} transactions")
        
        rewards = self.analyze_rewards()
        print(f"✅ REWARDS: Analyzed")
        
        relevance = self.analyze_relevance()
        print(f"✅ RELEVANCE: Analyzed")
        
        recognition = self.analyze_recognition()
        print(f"✅ RECOGNITION: Analyzed")
        
        # Final aggregated summary
        final_df = self.customers.merge(
            rewards[['customer_id', 'total_spend', 'total_points', 'redemption_rate']], 
            on='customer_id', how='left'
        ).merge(
            relevance[['customer_id', 'relevance_score', 'is_relevant_offer']], 
            on='customer_id', how='left'
        ).merge(
            recognition[['customer_id', 'clv', 'recognition_tier', 'recognition_score']], 
            on='customer_id', how='left'
        )
        
        # Overall Loyalty Score (average of 3R scores)
        final_df['rewards_score'] = (final_df['redemption_rate'] / 100 * 100).fillna(0)
        final_df['loyalty_score'] = (
            final_df['rewards_score'] * 0.3 + 
            final_df['relevance_score'] * 0.35 + 
            final_df['recognition_score'] * 0.35
        ).round(2)
        
        self.results['summary'] = final_df
        return final_df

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

# ============================================
# PART 4: MAIN EXECUTION
# ============================================

def main():
    """Run the complete 3R Loyalty Analytics product"""
    
    print("="*60)
    print("🚀 3R LOYALTY ANALYTICS ENGINE")
    print("🎁 Rewards  |  🎯 Relevance  |  ⭐ Recognition")
    print("="*60)
    
    # 1. Generate dummy data
    print("\n📦 Generating dummy customer data...")
    customers_df, transactions_df = generate_dummy_data(n_customers=100)
    print(f"   ✅ {len(customers_df)} customers created")
    print(f"   ✅ {len(transactions_df)} transactions created")
    
    # 2. Run analytics
    print("\n🔬 Running 3R Analytics...")
    engine = Loyalty3RAnalytics(customers_df, transactions_df)
    results_df = engine.run_full_analysis()
    
    # 3. Generate dashboard
    print("\n📊 Generating HTML Dashboard...")
    html_output = generate_html_dashboard(customers_df, transactions_df, results_df, engine)
    
    # 4. Save to file
    output_file = 'loyalty_dashboard_3r.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print(f"\n✅ Dashboard saved to: {output_file}")
    print(f"   📂 Open in browser: file://{os.path.abspath(output_file)}")
    
    # 5. Print sample insights
    print("\n" + "="*60)
    print("📈 SAMPLE 3R INSIGHTS")
    print("="*60)
    
    avg_rewards = results_df['rewards_score'].mean()
    avg_relevance = results_df['relevance_score'].mean()
    avg_recognition = results_df['recognition_score'].mean()
    avg_loyalty = results_df['loyalty_score'].mean()
    
    print(f"🎁 Rewards Score:      {avg_rewards:.1f}%  (Redemption rate: {results_df['redemption_rate'].mean():.1f}%)")
    print(f"🎯 Relevance Score:    {avg_relevance:.1f}%  ({results_df['is_relevant_offer'].sum()} customers matched)")
    print(f"⭐ Recognition Score:  {avg_recognition:.1f}%  (Top tier: {len(results_df[results_df['recognition_tier'] == 'Diamond'])} Diamonds)")
    print(f"🏆 Overall Loyalty:    {avg_loyalty:.1f}%")
    
    print("\n🔍 Top Performing Customer:")
    top = results_df.nlargest(1, 'loyalty_score').iloc[0]
    print(f"   {top['customer_id']} | {top['segment']} | {top['recognition_tier']} | Loyalty: {top['loyalty_score']:.1f}% | CLV: ${top['clv']:,.0f}")
    
    print("\n" + "="*60)
    print("🎉 Done! Open the HTML file to view your interactive dashboard.")
    print("="*60)
    
    return output_file

if __name__ == "__main__":
    main()