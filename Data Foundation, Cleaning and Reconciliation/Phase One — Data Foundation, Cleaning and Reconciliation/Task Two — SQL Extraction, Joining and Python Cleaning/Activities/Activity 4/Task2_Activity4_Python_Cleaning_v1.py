"""Task Two Python cleaning, v1.0. Conservative and reversible.
Run from a folder containing the three source CSVs. No rows are deleted.
"""
import pandas as pd
from pathlib import Path
INPUT=Path(".")
OUTPUT=Path("prepared_v1")
OUTPUT.mkdir(exist_ok=True)
FILES={
 "customer":("Customer_Master_Snapshot.csv","Customer_Master_Prepared_v1.csv","customer_id"),
 "sales":("Sales_Transaction_Cleaned(2).csv","Sales_Transactions_Prepared_v1.csv","transaction_id"),
 "events":("Customer_Behaviour_Events.csv","Behaviour_Events_Prepared_v1.csv","event_id"),
}
for name,(filename,out,key) in FILES.items():
    df=pd.read_csv(INPUT/filename,low_memory=False)
    for col in [c for c in df.columns if c.endswith("_date")]:
        dt=pd.to_datetime(df[col],errors="coerce",utc=True)
        df[col+"_parsed_utc"]=dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        df[col+"_parse_issue"]=dt.isna() & df[col].notna()
    for col in [c for c in df.columns if c in ("unit_price","net_revenue","cost_amount")]:
        df[col+"_rounded_2dp"]=pd.to_numeric(df[col],errors="coerce").round(2)
    df["task2_duplicate_key_flag"]=df[key].duplicated(keep=False)
    if name=="customer":
        reg=pd.to_datetime(df["registration_date"],errors="coerce",utc=True)
        snap=pd.to_datetime(df["snapshot_date"],errors="coerce",utc=True)
        last=pd.to_datetime(df["last_activity_date"],errors="coerce",utc=True)
        df["task2_registration_after_snapshot_flag"]=reg>snap
        df["task2_last_activity_before_registration_flag"]=last<reg
        df["task2_missing_last_activity_flag"]=df["last_activity_date"].isna()
    if name=="sales":
        df["task2_nonpositive_quantity_flag"]=pd.to_numeric(df["quantity"],errors="coerce")<=0
        df["task2_nonpositive_unit_price_flag"]=pd.to_numeric(df["unit_price"],errors="coerce")<=0
        df["task2_revenue_vs_qty_price_difference"]=pd.to_numeric(df["net_revenue"],errors="coerce")-(pd.to_numeric(df["quantity"],errors="coerce")*pd.to_numeric(df["unit_price"],errors="coerce"))
    if name=="events":
        df["task2_negative_session_length_flag"]=pd.to_numeric(df["session_length_sec"],errors="coerce")<0
        df["task2_negative_pages_viewed_flag"]=pd.to_numeric(df["pages_viewed"],errors="coerce")<0
    df.to_csv(OUTPUT/out,index=False)
    print(f"{name}: {len(df)} source rows -> {len(df)} prepared rows")
