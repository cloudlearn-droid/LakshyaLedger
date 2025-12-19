# scripts/reset_full_database.py

import sqlite3
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(ROOT, "data", "expense.db")

print("RESETTING DB:", DB)

conn = sqlite3.connect(DB)
cur = conn.cursor()

###############################
# 1. DELETE ALL EXISTING DATA
###############################

tables = ["transactions", "subcategories", "categories", "settings"]

for tbl in tables:
    print(f"Clearing table: {tbl}")
    cur.execute(f"DELETE FROM {tbl}")

conn.commit()


##############################################
# 2. INSERT CLEAN HIERARCHICAL CATEGORY DATA
##############################################

parents_and_subs = {
    "Housing": [
        "Rent / Mortgage",
        "Maintenance",
        "Utilities (Electricity, Water, Gas)"
    ],
    "Transportation": [
        "Fuel",
        "Public Transport",
        "Vehicle Maintenance",
        "Parking / Toll",
        "Taxi / Ride-hailing",
    ],
    "Food & Dining": [
        "Groceries",
        "Restaurants",
        "Cafes & Snacks",
        "Food Delivery"
    ],
    "Bills & Utilities": [
        "Internet",
        "Mobile Recharge / Postpaid",
        "Electricity",
        "Water",
        "Gas",
        "DTH / Streaming subscriptions"
    ],
    "Shopping": [
        "Clothes",
        "Electronics",
        "Home Items",
        "Personal Items"
    ],
    "Health & Fitness": [
        "Medical",
        "Pharmacy",
        "Gym / Sports",
        "Health Insurance"
    ],
    "Entertainment": [
        "Movies",
        "Events",
        "Gaming",
        "Subscriptions"
    ],
    "Personal Care": [
        "Salon / Grooming",
        "Self-care items",
        "Cosmetics"
    ],
    "Education": [
        "Courses",
        "Books",
        "Kids' Education"
    ],
    "Finance": [
        "Loan EMI",
        "Insurance",
        "Investments",
        "Bank Charges"
    ],
    "Travel": [
        "Flights / Train",
        "Hotels",
        "Travel Activities",
        "Local Transport (during trips)"
    ],
    "Family & Household": [
        "Groceries (Separate)",
        "Home services",
        "Childcare",
        "Pet care"
    ],
    "Gifts & Donations": [
        "Gifts",
        "Charity"
    ],
    "Miscellaneous": [
        "General"
    ],
    "Business / Freelancing": [
        "Software tools",
        "Office supplies",
        "Client expenses",
        "Travel for work"
    ],
    "Savings & Investments": [
        "Mutual Funds",
        "Emergency Fund",
        "Recurring Deposits",
        "Crypto"
    ],
    "Taxes": [
        "Income tax",
        "GST",
        "Professional tax"
    ]
}

###################################
# 3. INSERT CLEAN STRUCTURE
###################################

for parent, subs in parents_and_subs.items():
    # Insert parent category
    cur.execute("INSERT INTO categories(name, type) VALUES(?, ?)",
                (parent, "expense"))
    parent_id = cur.lastrowid

    # Insert subcategories
    for s in subs:
        cur.execute(
            "INSERT INTO subcategories(name, category_id) VALUES(?, ?)",
            (s, parent_id)
        )

conn.commit()
conn.close()

print("\n✔ DATABASE RESET COMPLETED SUCCESSFULLY!")
