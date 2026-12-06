# Task Three verification script — v1.0
# Re-runs source/prepared row, column, missingness, key and date checks.
from pathlib import Path
import pandas as pd
BASE=Path("/mnt/data")
SRC=BASE/"phase_one_inputs"
T2=BASE/"Task_Two_SQL_Extraction_Joining_Python_Cleaning"
FILES={
 "customer":(SRC/"Customer_Master_Snapshot.csv",T2/"Customer_Master_Prepared_v1.csv","customer_id","snapshot_date"),
 "sales":(BASE/"Sales_Transaction_Cleaned(2).csv",T2/"Sales_Transactions_Prepared_v1.csv","transaction_id","transaction_date"),
 "behaviour":(SRC/"Customer_Behaviour_Events.csv",T2/"Behaviour_Events_Prepared_v1.csv","event_id","event_date"),
}
for name,(src,out,key,date_col) in FILES.items():
    a=pd.read_csv(src,dtype=str,keep_default_na=False)
    b=pd.read_csv(out,dtype=str,keep_default_na=False)
    print(name, "source_rows",len(a),"prepared_rows",len(b),"row_diff",len(b)-len(a))
    print("source_columns_retained",set(a.columns).issubset(b.columns))
    print("original_values_unchanged",len(a)==len(b) and a[list(a.columns)].equals(b[list(a.columns)]))
    for stage,df in [("source",a),("prepared",b)]:
        s=df[key]
        print(stage,"key_blank",int((s=="").sum()),"duplicate_key_rows",int(s[s!=""].duplicated().sum()))
        dt=pd.to_datetime(df[date_col].replace("",pd.NA),errors="coerce",utc=True)
        print(stage,"date_missing",int(df[date_col].eq("").sum()),"date_unparseable",int((df[date_col].ne("") & dt.isna()).sum()))
