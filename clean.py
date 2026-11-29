"""
ISM2411 Lab 14 - Clean a Messy Sales CSV
Francisco Sanchez Brochini
Run with: python clean.py

Self-Assessment

1. I found it most unclear how to deal with missing data for quantity sold. Although
   using the mean for this allows the rows to stay in the dataset, it also produces an
   invented value. I had to exclude the 9,999 dummy rows from the calculation for the
   mean, as otherwise the result would have been unreasonably high. Before applying these
   changes to actual data, I would want to find out the reason the data is missing. If it
   was due to a computer problem, then I would fill in the data. However, if the orders
   were canceled, I would prefer to remove them.

2. I reviewed my comments so that they explain my reasoning behind decisions. For
   instance, I state that rows missing order_id or order_date are removed because without
   these it is impossible to both identify and date an order. Negative revenue is also
   not removed, as this represents a genuine refund to a customer.

3. I was surprised by just how influential a small number of incorrect rows could be. The
   three rows with a quantity sold of 9,999 created the illusion that the average
   quantity sold was around 11. In contrast, the median was just 3. Furthermore, I was
   surprised to find negative unit prices. In fact, these represented refunds and were
   therefore not errors.
"""

import pandas as pd

# Exercise 1: Inspect
df = pd.read_csv('data/messy_sales.csv')
print("Exercise 1: Inspect")
df.info()
print(df.isnull().sum())
print()

# Data quality issues I found:
# 1. Of all the columns, customer ID has the highest number of missing data points, with
#    362 (around 7.5%) absent from 4,800 rows.
# 2. Unit price is in text format (str) because it includes symbols such as the dollar
#    sign and commas (for example $1,010.99). Refunds are also noted with a preceding
#    minus sign, e.g. -$19.99.
# 3. Order date is also in text form. Apart from containing incorrect data such as TBD,
#    unknown and 00/00/0000, dates are also presented in differing styles, including
#    March 20 2025.
# 4. Quantity sold is in float format because there are 94 missing data points (around 2%
#    of rows).
# 5. Region and order ID both have missing data, with 111 (around 2.3%) and 31 rows
#    respectively.

# Exercise 2: Standardize column names
df.columns = df.columns.str.lower().str.replace(' ', '_')
print("Exercise 2: Standardize column names")
print(df.columns.tolist())
print()

# Exercise 3: Handle missing values
print("Exercise 3: Handle missing values")
print("Shape before:", df.shape)

# Remove rows where order_id and/or order_date are missing. As these show what order
# it was and when it was made, a row without this information cannot be followed up or
# related to anything. There is also no justifiable method of estimating this data.
df = df.dropna(subset=['order_id', 'order_date'])

# Fill in the mean for any missing quantity sold data. As only roughly 2% of rows are
# missing, this allows those orders to remain in the dataset so their prices and
# revenue can still be analyzed. The 9,999 dummy rows are not included in the mean
# because they would otherwise raise it to around 11. In comparison, typical orders
# have quantities sold nearer to 5.
real_qty_mean = df.loc[df['quantity_sold'] != 9999, 'quantity_sold'].mean()
df['quantity_sold'] = df['quantity_sold'].fillna(real_qty_mean)

# Enter 'Unknown' for missing data in region and customer ID. As these are text based,
# there is no mean value to fill them with. Nevertheless, the price, quantity and date
# data in those rows can still be used to analyze sales.
df['region'] = df['region'].fillna('Unknown')
df['customer_id'] = df['customer_id'].fillna('Unknown')

print("Shape after:", df.shape)
print(df.isnull().sum())
print()

# Exercise 4: Fix types
print("Exercise 4: Fix types")
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print("Dates that became NaT:", df['order_date'].isna().sum())

# Strip the "$" and the thousands "," so the text can become a number.
# The minus sign stays, so a return like "-$45.00" becomes -45.0.
df['unit_price'] = df['unit_price'].str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)

# Round before converting so a filled mean like 5.05 becomes 5 instead of being cut off.
df['quantity_sold'] = df['quantity_sold'].round().astype(int)

df['revenue'] = (df['unit_price'] * df['quantity_sold']).round(2)
print(df.dtypes)
print()

# Exercise 5: Check duplicates
print("Exercise 5: Check duplicates")
print("Duplicate rows:", df.duplicated().sum())
# Exact duplicate rows are the same order entered twice, which would double count revenue.
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)
print()

# Exercise 6: Describe
print("Exercise 6: Describe")
print(df.describe())
print()

# Suspicious statistics:
# 1. Although the highest value for quantity sold is 9,999, the median is just 3. No
#    office supply order could possibly have such a high quantity, so it is most likely
#    that this figure was entered as a dummy value by somebody who did not know the
#    correct amount. This greatly inflates the mean quantity sold.
# 2. Both unit price and revenue have negative values. This is due to refunds, so it is
#    valid data and should not be removed.
# 3. Zero values for quantity sold may represent canceled or unshipped orders.

# As dummy data, the 9,999 rows should be removed. If they were not, both the total
# and mean revenue would be greatly overestimated.
df = df[df['quantity_sold'] != 9999]
print("Shape after dropping 9,999 placeholders:", df.shape)
print()

# Exercise 7: Save
print("Exercise 7: Save")
df.to_csv('data/clean_sales.csv', index=False)

check = pd.read_csv('data/clean_sales.csv')
check.info()
print()

# order_date comes back as text because a CSV has no date type, so parse it again.
check = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])
check.info()
