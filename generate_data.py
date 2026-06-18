import pandas as pd
import numpy as np
from faker import Faker
import random

fake = Faker()
random.seed(42)
np.random.seed(42)

def generate_dirty_data(num_rows=100):
    data = []
    
    for i in range(num_rows):
        # Intentionally create some duplicate IDs later, but start unique
        user_id = f"USR{1000 + i}"
        
        # 1. Messy Casing & Spacing for Names
        name = fake.name()
        if random.random() < 0.3:
            name = f"  {name.lower()}  " if random.random() < 0.5 else name.upper()
            
        # 2. Introduce Missing Emails
        email = fake.email() if random.random() > 0.1 else np.nan
        
        # 3. Outliers and Missing values in Age
        if random.random() < 0.05:
            age = random.choice([-5, 150, 200]) # Outliers
        elif random.random() < 0.1:
            age = np.nan # Missing
        else:
            age = random.randint(18, 70)
            
        # 4. Inconsistent Date Formats
        dt = fake.date_between(start_date='-2y', end_date='today')
        date_format = random.choice(['%Y-%m-%d', '%d/%m/%Y', '%B %d, %Y'])
        signup_date = dt.strftime(date_format)
        
        data.append([user_id, name, email, age, signup_date])
        
    df = pd.DataFrame(data, columns=['user_id', 'name', 'email', 'age', 'signup_date'])
    
    # 5. Inject Exact Duplicate Rows
    duplicates = df.sample(n=5, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # 6. Inject Partial Duplicates (Same ID, different data)
    partial_dup = pd.DataFrame([
        ['USR1010', 'Duplicate Test', 'test@example.com', 25, '2025-01-01']
    ], columns=df.columns)
    df = pd.concat([df, partial_dup], ignore_index=True)
    
    # Shuffle and save
    df = df.sample(frac=1).reset_index(drop=True)
    df.to_csv('data/raw_users.csv', index=False)
    print("✅ Messy dataset successfully created at 'data/raw_users.csv'!")

if __name__ == "__main__":
    generate_dirty_data(100)