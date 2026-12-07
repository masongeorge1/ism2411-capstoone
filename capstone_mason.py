"""
ISM2411 Capstone — [Accounting] Analysis
Author: [Mason George]
Date:   [Dec 7 2:07 A.M.]

Business Questions:
  1. [how often do we pay on time?]
  2. [what are we spending the most on?]
  3. [what data are we the worst at keeping track of?]

AI DISCLOSURE: i copy and pasted the rules for ai disclosure concerning the capstone and said not to break any of the rules so that it wouldnt do anything against policy
SUMMARY: helped with syntax, data cleaning, fixing errors, creating charts, and understanding assignment requirements.
"""
import matplotlib.pyplot as plt
import pandas as pd
# 1. LOAD
DATA_FILE = "data/capstone_accounting.csv"
df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

#IDENTIFY

#below shows the grammar inconsistencies
print(df["Expense Category"].value_counts())

#nothing wrong with these
print(df["Department"].value_counts())
print(df["Payment Terms"].value_counts())
print(df["Vendor"].value_counts())

#finds duplicates in the data there is 40
print(df.duplicated().sum())

# already know 29 dates are missing, but this will show if there are any other issues with the date format
# there were 88 total so that means 59 of them are in the wrong format
print(pd.to_datetime(df["Invoice Date"], errors="coerce").isna().sum())

#after running this code it says that 0 could not be converted 
print(pd.to_numeric(df["Amount"].str.replace("$", "", regex=False).str.replace(",", "", regex=False)).isna().sum())

#shows how many negative amounts there are which is 134
print((pd.to_numeric(df["Amount"].str.replace("$", "", regex=False).str.replace(",", "", regex=False)) < 0).sum())

#counts days to pay greater than 365 which was 3

print((df["Days To Pay"] > 365).sum())

# end of identification

# CLEANUP

#drops duplicates
df = df.drop_duplicates()

#reprints (rows , columns) to show that it dropped the 40 dupes
print(df.shape)

#strips (blank spaces) and reprints the list of details
df["Expense Category"] = df["Expense Category"].str.strip()
df["Expense Category"] = df["Expense Category"].str.title()

# this changes the misspelled categories to the correctly spelled ones
df["Expense Category"] = df["Expense Category"].replace("Office Suplies", "Office Supplies")
df["Expense Category"] = df["Expense Category"].replace("Sofware", "Software")

#actually changes the numbers that couldnt be converted 
df["Amount"] = (pd.to_numeric(df["Amount"].str.replace("$", "", regex=False).str.replace(",", "", regex=False)))
                
print(df["Expense Category"].value_counts())

#using df info to see change
df.info()

#prints list of invoices that have failed to convert or are missing
print(df[pd.to_datetime(df["Invoice Date"], errors="coerce").isna()])

df["Invoice Date"] = pd.to_datetime(df["Invoice Date"], format="mixed", errors="coerce")
df.info()

"""
checking missing dates after recovery of errored dates there is 42
i kept the rows in rather than deleting because the other data in the rows it still useful
could also be estimated because it looks like the data is organized by date 
but there are some that fall on inbetweens so guessing is not good
"""
print(df["Invoice Date"].isna().sum())

#changed missing departments to unkown because i still know category and could possibly change it later
df["Department"] = df["Department"].fillna("Unknown")
print(df["Department"].value_counts())
print(df["Department"].isna().sum())

#chose to leave days to pay missing because accounting invoice should be as accurate as possible with no guess

#separated the negatives to make them easier to pull up
positive = df[df["Amount"] >= 0]
negative = df[df["Amount"] < 0]
print(positive)
print(negative)

#prints days to pay over 365 so that i can easily view high values
print(df[df["Days To Pay"] > 365])

#makes all columns lowercase with _ inbetween just_like_this
df.columns = df.columns.str.lower().str.replace(" ", "_")
print(df.columns)

#save clean data to new folder
df.to_csv("clean_data.csv", index=False)

#solving business question how often are we paying on time

# shows values that are maxed out and just sets them to missing because there is no way we took 9999 days to pay
print((df["days_to_pay"] == 9999).sum())
df["days_to_pay"] = df["days_to_pay"].replace(9999, float("nan"))
print(df["days_to_pay"].isna().sum())

# sets pay terms to int so i can compare them to eachother
df["payment_terms"] = df["payment_terms"].str.replace("Net ", "").astype(int)

#making sum on paid ontime and paidlate so i can compare in the future
paid_ontime = (df["payment_terms"] <= df["days_to_pay"]).sum()
paid_late = (df["payment_terms"] > df["days_to_pay"]).sum()
print(paid_ontime)
print(paid_late)

#creates chart for payments ontime and late
plt.figure()
plt.bar(["paid_ontime", "paid_late"], [2263, 2600])
plt.title("on time vs. late")
plt.xlabel("Category")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("charts/chart1.png", dpi=150, bbox_inches="tight")
plt.show()

#finds % we payed on time which was 46.54
ontime_percent = (paid_ontime / 4863) * 100
print(f"{ontime_percent:.2f}%")

#question 2 was what are we spending the most on?

#groups categories by sum of all values
totals = df.groupby("expense_category")["amount"].sum()

#chart
plt.figure()
totals.plot(kind="bar")
plt.title("expense_totals")
plt.xlabel("expense_category")
plt.ylabel("amount ($)")
plt.xticks(rotation=45)
plt.ticklabel_format(style="plain", axis="y")
plt.tight_layout()
plt.savefig("charts/chart2.png", dpi=150, bbox_inches="tight")
plt.show()

#sorts values from highest to lowest based on category totals
print(totals.sort_values(ascending=False))

# question 3 was what data are we doing the worst at keeping track of?

#this finds all missing vales per category and adds them adn prints 
#i also remembered that i changed missing values to unkowns in departments and
#those unkowns totaled to 103 making them the highest missed
missing = df.isna().sum()
print(missing)

#i didnt want to undo my cleaning of unkowns so i did this 
#which adds unkowns and makes them a number that i can track

(df["department"] == "Unknown").sum()
missing["department"] = 103

#this filters out 0's since only 3 sections have missing values
missing = missing[missing > 0]

#chart
plt.figure()
missing.plot(kind="bar")
plt.title("Totals of Missing values")
plt.xlabel("Section in Data")
plt.ylabel("Number of Missing Values")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/chart3.png", dpi=150, bbox_inches="tight")
plt.show()

