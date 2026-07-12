"""

Updated : 2026-07-12

"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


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


if __name__ == "__main__":
    # Generate dummy data
    df_customers, df_transactions = generate_dummy_data(n_customers=100)
    
    # Save to CSV
    df_customers.to_csv('dummy_customers.csv', index=False)
    df_transactions.to_csv('dummy_transactions.csv', index=False)
    
    print("Dummy data generated and saved to 'dummy_customers.csv' and 'dummy_transactions.csv'.")