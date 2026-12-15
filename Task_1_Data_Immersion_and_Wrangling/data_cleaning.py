"""
TASK 1: Data Immersion & Wrangling
Run: python data_cleaning.py
Input: raw_sales_dataset.csv (same folder)
Output: cleaned_dataset.csv and data_quality_report.txt
Note: The dataset is synthetic and created for practice.
"""
import pandas as pd

df = pd.read_csv("raw_sales_dataset.csv")
rows_before = len(df)

# Standardize text fields
for col in ["Customer_Name", "Region", "Product", "Sales_Channel"]:
    df[col] = df[col].astype("string").str.strip().str.title()

# Convert fields to correct data types
df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce", dayfirst=True)
for col in ["Quantity", "Unit_Price_INR", "Customer_Age"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove exact duplicate rows
duplicates_removed = int(df.duplicated().sum())
df = df.drop_duplicates()

# Mark invalid values as missing
df.loc[(df["Quantity"] <= 0) | (df["Quantity"] > 20), "Quantity"] = pd.NA
df.loc[df["Unit_Price_INR"] <= 0, "Unit_Price_INR"] = pd.NA
df.loc[(df["Customer_Age"] < 18) | (df["Customer_Age"] > 100), "Customer_Age"] = pd.NA

# Fill missing numeric values
df["Quantity"] = df["Quantity"].fillna(df["Quantity"].median()).round().astype(int)
df["Unit_Price_INR"] = df["Unit_Price_INR"].fillna(
    df.groupby("Product")["Unit_Price_INR"].transform("median")
)
df["Customer_Age"] = df["Customer_Age"].fillna(df["Customer_Age"].median()).round().astype(int)

# Fill missing categorical/text values
for col in ["Region", "Product", "Sales_Channel", "Customer_Name"]:
    df[col] = df[col].fillna(df[col].mode().iloc[0])
df["Feedback"] = df["Feedback"].fillna("").astype(str).str.strip().replace("", "No feedback")

# Fill invalid/missing dates with median date and standardize format
df["Order_Date"] = df["Order_Date"].fillna(df["Order_Date"].median())
df["Order_Date"] = df["Order_Date"].dt.strftime("%Y-%m-%d")

# Feature engineering
df["Customer_Age_Group"] = pd.cut(
    df["Customer_Age"], bins=[17, 25, 35, 50, 100],
    labels=["18-25", "26-35", "36-50", "51+"]
).astype(str)
df["Total_Sales_INR"] = (df["Quantity"] * df["Unit_Price_INR"]).round(2)

df.to_csv("cleaned_dataset.csv", index=False)

report = f"""DATA QUALITY REPORT
Rows before cleaning: {rows_before}
Exact duplicate rows removed: {duplicates_removed}
Rows after cleaning: {len(df)}
Missing values remaining: {int(df.isna().sum().sum())}
Columns after feature engineering: {len(df.columns)}
Output: cleaned_dataset.csv
"""
with open("data_quality_report.txt", "w", encoding="utf-8") as f:
    f.write(report)
print(report)
