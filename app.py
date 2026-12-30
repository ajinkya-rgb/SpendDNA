
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

# SpendDNA - Personal Finance Analytics Tool

print("=" * 50)
print("       WELCOME TO SpendDNA")
print("   Personal Finance Analytics Tool")
print("=" * 50)

# Step 1: Load transaction dataset

file_path = "transactions.csv"

if os.path.exists(file_path):
    df = pd.read_csv(file_path)

    print("\nDataset loaded successfully!")
    print("Total transactions:", len(df))
    print("\nFirst 5 transactions:")
    print(df.head())

    # Step 2: Clean transaction data

    df["Amount"] = df["Amount"].astype(str)
    df["Amount"] = df["Amount"].str.replace(
        r"[^\d.-]", "", regex=True
    )
    df["Amount"] = pd.to_numeric(
        df["Amount"], errors="coerce"
    )

    df["Type"] = df["Type"].astype(str).str.upper().str.strip()
    df["Type"] = df["Type"].replace({
        "DEBIT": "DR",
        "CREDIT": "CR"
    })

    df["Date"] = pd.to_datetime(
        df["Date"], format="mixed", dayfirst=True, errors="coerce"
    )

    print("\nData cleaning completed!")

    # Step 3: Transaction Categorization

    def categorize_transaction(description):
        description = str(description).upper()

        if any(word in description for word in ["FOOD", "ZOMATO", "SWIGGY", "RESTAURANT"]):
            return "Food"
        elif any(word in description for word in ["AMAZON", "FLIPKART", "SHOPPING"]):
            return "Shopping"
        elif any(word in description for word in ["UBER", "OLA", "PETROL", "FUEL"]):
            return "Travel"
        elif any(word in description for word in ["ELECTRICITY", "BILL", "RECHARGE"]):
            return "Bills"
        elif any(word in description for word in ["NETFLIX", "HOTSTAR", "SPOTIFY"]):
            return "Entertainment"
        elif any(word in description for word in ["GROWW", "ZERODHA"]):
            return "Investment"
        elif "SALARY" in description:
            return "Income"
        else:
            return "Other"

    df["Category"] = df["Description"].apply(categorize_transaction)

    print("\nCategory Summary:")
    print(df["Category"].value_counts())

    # Step 4: Spending Analysis

    total_income = df.loc[df["Type"] == "CR", "Amount"].sum()
    total_expenses = df.loc[df["Type"] == "DR", "Amount"].sum()
    average_expense = df.loc[df["Type"] == "DR", "Amount"].mean()

    print("\n===== SPENDING ANALYSIS =====")
    print("Total Income:", round(total_income, 2))
    print("Total Expenses:", round(total_expenses, 2))
    print("Average Expense:", round(average_expense, 2))

    expense_data = df[df["Type"] == "DR"]
    category_spending = expense_data.groupby("Category")["Amount"].sum()

    print("\nHighest Spending Category:")
    print(category_spending.sort_values(ascending=False))

    # Step 5: Unusual Transaction Detection

    expense_data = df[df["Type"] == "DR"].copy()

    average = expense_data["Amount"].mean()
    standard_deviation = expense_data["Amount"].std()

    threshold = average + (2 * standard_deviation)

    unusual_transactions = expense_data[
        expense_data["Amount"] > threshold
    ]

    print("\n===== UNUSUAL TRANSACTION DETECTION =====")
    print("Average Expense:", round(average, 2))
    print("Unusual Transaction Limit:", round(threshold, 2))

    print("\nUnusual Transactions Found:",
          len(unusual_transactions))

    print("\nUnusual Transaction Details:")

    print(unusual_transactions[
        ["Date", "Description", "Amount", "Category"]
    ].head(10))
        # Step 6: Monthly Spending Analysis

    monthly_data = expense_data.dropna(subset=["Date"]).copy()

    monthly_data["Month"] = monthly_data["Date"].dt.strftime("%Y-%m")

    monthly_summary = monthly_data.groupby("Month")["Amount"].sum()

    print("\n===== MONTHLY SPENDING ANALYSIS =====")
    print(monthly_summary)
    # Step 7: Monthly Spending Graph

    plt.figure(figsize=(10, 5))

    monthly_summary.plot(kind="bar")

    plt.title("Monthly Spending Analysis")
    plt.xlabel("Month")
    plt.ylabel("Total Spending")
    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig("monthly_spending.png")

    plt.show()

    print("\nMonthly Spending Graph Generated Successfully!")
        # Step 8: Category-wise Spending Graph

    plt.figure(figsize=(10, 5))

    category_spending.sort_values(ascending=False).plot(kind="bar")

    plt.title("Category-wise Spending Analysis")
    plt.xlabel("Spending Category")
    plt.ylabel("Total Spending")
    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig("category_spending.png")

    plt.show()

    print("\nCategory-wise Spending Graph Generated Successfully!")
        # Step 9: Spending Personality Analysis

    print("\n===== SPENDING PERSONALITY ANALYSIS =====")

    known_categories = category_spending.drop(
        "Other", errors="ignore"
    )
    if not known_categories.empty:

        top_category = known_categories.idxmax()

        if top_category == "Shopping":
            personality = "The Shopper"
        elif top_category == "Food":
            personality = "The Foodie"
        elif top_category == "Travel":
            personality = "The Explorer"
        elif top_category == "Entertainment":
            personality = "The Entertainer"
        elif top_category == "Investment":
            personality = "The Investor"
        elif top_category == "Bills":
            personality = "The Planner"
        else:
            personality = "The Balanced Spender"

        print("Your Spending Personality:", personality)
        print("Based on Highest Category:", top_category)

    else:
        print("Not enough category data for personality analysis.")

    # Step 10: NumPy Spending Statistics

    amounts = expense_data["Amount"].dropna().to_numpy()

    print("\n===== NUMPY SPENDING STATISTICS =====")
    print("Minimum Expense:", round(np.min(amounts), 2))
    print("Maximum Expense:", round(np.max(amounts), 2))
    print("Median Expense:", round(np.median(amounts), 2))
    print("Standard Deviation:", round(np.std(amounts), 2))
        # STEP 11: PDF REPORT GENERATION

    pdf = SimpleDocTemplate("SpendDNA_Report.pdf", pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("SpendDNA - Personal Finance Report", styles["Title"]))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("Spending Summary", styles["Heading2"]))
    elements.append(Paragraph(f"Total Income: {total_income:.2f}", styles["Normal"]))
    elements.append(Paragraph(f"Total Expenses: {total_expenses:.2f}", styles["Normal"]))
    elements.append(Paragraph(f"Average Expense: {average_expense:.2f}", styles["Normal"]))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("Spending Personality", styles["Heading2"]))
    elements.append(Paragraph(f"Your Personality: {personality}", styles["Normal"]))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("Monthly Spending Graph", styles["Heading2"]))
    elements.append(Image("monthly_spending.png", width=450, height=220))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("Category-wise Spending Graph", styles["Heading2"]))
    elements.append(Image("category_spending.png", width=450, height=220))

    pdf.build(elements)

    print("\nPDF Report Generated Successfully!")

else:
    print("\nError: transactions.csv file not found!")

 