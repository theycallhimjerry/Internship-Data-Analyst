# Reproducible profiling script for Task One Activities 3–5
# Run in a folder containing Sales_Transaction_Cleaned(2).csv,
# Customer_Behaviour_Events.csv, Customer_Master_Snapshot.csv,
# Data_Source_Documentation.csv and EDA_Quality_Profile.xlsx.
import pandas as pd
from pathlib import Path
p=Path('.')
sales=pd.read_csv(p/'Sales_Transaction_Cleaned(2).csv')
events=pd.read_csv(p/'Customer_Behaviour_Events.csv')
customers=pd.read_csv(p/'Customer_Master_Snapshot.csv')
docs=pd.read_csv(p/'Data_Source_Documentation.csv')
eda=pd.read_excel(p/'EDA_Quality_Profile.xlsx')
for name,df,key,date in [
    ('sales',sales,'transaction_id','transaction_date'),
    ('events',events,'event_id','event_date'),
    ('customers',customers,'customer_id','registration_date')]:
    print(name, 'rows=',len(df),'columns=',len(df.columns),
          'key_nulls=',df[key].isna().sum(),
          'key_duplicates=',df[key].duplicated().sum(),
          'exact_duplicate_rows=',df.duplicated().sum(),
          'missing_cells=',df.isna().sum().sum())
    parsed=pd.to_datetime(df[date],errors='coerce')
    print(date,'invalid=',parsed.isna().sum(),'min=',parsed.min(),'max=',parsed.max())
print('customer-sales ID intersection:',len(set(customers.customer_id)&set(sales.customer_id)))
print('customer-events ID intersection:',len(set(customers.customer_id)&set(events.customer_id)))
print('sales-events ID intersection:',len(set(sales.customer_id)&set(events.customer_id)))
