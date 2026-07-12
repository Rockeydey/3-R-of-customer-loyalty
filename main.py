"""

Updated : 2026-07-12

"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

# UDF
from src.dummy_data import generate_dummy_data # Generate dummy data function
from src.analytics import Loyalty3RAnalytics # 3R Analytics Engine
from src.html_generator import generate_html_dashboard # HTML Dashboard Generator
from src.load_config import load_json_config # Load configuration settings


# Load configuration settings
local_config_path = "config/local.json"
local_config = load_json_config(local_config_path)



# ============================================
# MAIN EXECUTION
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
    output_file = os.path.join(local_config["html_output_path"], "loyalty_dashboard_3r.html")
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