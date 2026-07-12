"""

Updated: 2026-07-12

"""


import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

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