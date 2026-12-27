import datetime
import os.path
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


print('_________CSV ingestion and preview_______________')
df_customers_csv = pd.read_csv('CSV_s1/customers.csv')
df_products_csv = pd.read_csv('CSV_s1/products.csv')
df_transactions_csv = pd.read_csv('CSV_s1/transactions.csv')

df_customers_csv.columns = df_customers_csv.columns.str.replace("'", "").str.strip()
df_products_csv.columns = df_products_csv.columns.str.replace("'", "").str.strip()
df_transactions_csv.columns = df_transactions_csv.columns.str.replace("'", "").str.strip()

# TOP 5 records
print(df_customers_csv.head())
print(df_products_csv.head())
print(df_transactions_csv.head())


print('-----------Customer purchasing more than 3 products-------------')
print('2 Customer purchasing more than 3 products')
customers_purchased = df_transactions_csv.groupby('custno')['productno'].nunique().reset_index(name='product_count')
filtered_customers = customers_purchased[customers_purchased['product_count'] > 3]
print(filtered_customers.head())


print('------------Top 5 most demanded products--------------------')
print('Top 5 most demanded products')
quantity_sold = df_transactions_csv.groupby('productno')['amount'].sum().reset_index(name='demanded_values')
top_products = quantity_sold.sort_values(by='demanded_values', ascending=False)
top_5_products = pd.merge(top_products, df_products_csv, on='productno')
print(top_5_products[['productno', 'productName', 'demanded_values']].head())


print('______________Top 5 transactions amount-------------------')
print('Top 5 transactions amount')
df_transactions_csv['amount'] = pd.to_numeric(df_transactions_csv['amount'],errors='coerce')
invalid_amount = df_transactions_csv[df_transactions_csv['amount'].isna()]
valid_amount = df_transactions_csv[df_transactions_csv['amount'].notna().copy()]
top_5_transactions = valid_amount.sort_values(by=['amount', 'txnno'], ascending=[False, True])
print(top_5_transactions.head())


print('--------------Distinct professions------------------')
print('Distinct professions')
column_name = 'profession' if 'profession' in df_customers_csv.columns else 'Professions'
missing_profession = df_customers_csv[column_name].isna()
missing_count = missing_profession.sum()
valid_profession = df_customers_csv[column_name].dropna()
normalized = valid_profession.astype(str).str.strip().str.title()
unique_list = sorted(normalized.unique().tolist())
print(unique_list)
print(' missing professions count:', missing_count)


print('______________Highest customer age---------------')
print('Highest customer age')
numeric_age = pd.to_numeric(df_customers_csv['age'],errors='coerce')
age_filter = numeric_age.notna() & (numeric_age > 0) & (numeric_age <= 100)
invalid_or_missing_ages = len(numeric_age) - age_filter.sum()
valid_age = numeric_age[age_filter]
if not valid_age.empty:
    max_age = valid_age.max()
    print(f'Maximum_valid_age: {max_age}')
else:
    print('NO valid data result: NO valid age value exists')
print(f'Total missing or invalid age: {invalid_or_missing_ages}')


print('_____________Customer 923 transaction details_________________')
print('Customer 923 transaction details')
merged_data = pd.merge(df_customers_csv, df_transactions_csv, on='custno')
all_data = pd.merge(merged_data, df_products_csv, on='productno')
filtered = all_data[all_data['custno']== 923]
required_columns = ['custno', 'gender', 'age', 'profession', 'contactno', 'productno', 'productName',
                    'txndate', 'spendby', 'amount']
result = filtered[[col for col in required_columns if col in filtered.columns]]
if result.empty:
    print('Unmatched record found for custno= 923')
else:
    print(result)

print('--------------PSV ingestion and preview---------------')
print('PSV ingestion and preview')
df_customers_psv = pd.read_csv('PSV_s2/customers.txt', sep='|', header=None)
df_products_psv = pd.read_csv('PSV_s2/products.txt', sep='|', header=None)
df_transactions_psv = pd.read_csv('PSV_s2/transactions.txt', sep='|', header=None)

df_customers_psv.columns = ['custno','firstname','lastname','gender','age','profession','contactNo',
                            'emailId','city','state','isActive','createdDate','UpdatedDate']
df_products_psv.columns = ['productno','productName','Description','isActive','createdDate','UpdatedDate']
df_transactions_psv.columns = ['txnno','txndate','custno','amount','productno','spendby']

# Top 5 records
print(df_customers_psv.head())
print(df_products_psv.head())
print(df_transactions_psv.head())

print('_____________JSON ingestion and preview_______________')
print('JSON ingestion and preview')
df_customers_json = pd.read_json('JSON_s3/customers.json', lines=True)
df_products_json = pd.read_json('JSON_s3/products.json', lines=True)
df_transactions_json = pd.read_json('JSON_s3/transactions.json', lines=True)

# Top 5 records
print(df_customers_json.head())
print(df_products_json.head())
print(df_transactions_json.head())



print('-----------XML ingestion and preview_________________')
print('XML ingestion and preview')
df_customers_xml = pd.read_xml('XML_4/customers.xml', parser='etree', xpath='./customer')
df_products_xml = pd.read_xml('XML_4/products.xml', parser='etree', xpath='./product')
df_transactions_xml = pd.read_xml('XML_4/transactions.xml', parser='etree', xpath='./transaction')

print(df_customers_xml.head())
print(df_products_xml.head())
print(df_transactions_xml.head())



print('-----------Cross-source consolidation and reconciliation-----------')
df_customers_csv['data_source'] = 'CSV_s1'
df_customers_psv['data_source'] = 'PSV_s2'
df_customers_json['data_source'] = 'JSON_s3'
df_customers_xml['data_source'] = 'XML_s4'

# customers consolidation
combined_customers = pd.concat([df_customers_csv, df_customers_psv, df_customers_json, df_customers_xml],ignore_index=True)
print('customer source count:', combined_customers['data_source'].value_counts())

valid_cust = combined_customers[combined_customers['custno'].notna()]
invalid_cust = len(combined_customers) - len(valid_cust)

duplicate_cust = valid_cust[valid_cust.duplicated(subset=['custno'], keep=False)]
customer_conflicts = duplicate_cust.groupby('custno')['firstname'].nunique().gt(1).sum()

unique_customers = valid_cust.drop_duplicates(subset=['custno'], keep='first')
merge_customers = len(valid_cust) - len(unique_customers)

print('total customers:', len(combined_customers),
      'unique customers:', len(unique_customers),
      'merge customers:', merge_customers,
      'invalid cust:', invalid_cust,
      'customer conflicts:', int(customer_conflicts))
unique_customers.to_csv('unified_customers.csv', index=False)


# products consolidation
df_products_csv['data_source'] = 'CSV_s1'
df_products_psv['data_source'] = 'PSV_s2'
df_products_json['data_source'] = 'JSON_s3'
df_products_xml['data_source'] = 'XML_s4'

combined_product = pd.concat([df_products_csv, df_products_psv, df_products_json, df_products_xml],ignore_index=True)
print('prod source count:', combined_product['data_source'].value_counts())

valid_prod = combined_product[combined_product['productno'].notna()]
invalid_prod = len(combined_product) - len(valid_prod)

duplicate_prod = valid_prod[valid_prod.duplicated(subset=['productno'], keep=False)]
product_conflicts = (duplicate_prod.groupby('productno')['Description'].nunique().gt(1).sum())

unique_products = valid_prod.drop_duplicates(subset=['productno'], keep='first')
merge_products = len(valid_prod) - len(unique_products)

print('total products:', len(combined_product),
      'unique product:', len(unique_products),
      'merge products:', merge_products,
      'invalid prod:', invalid_prod,
      ' conflicts:', int(product_conflicts))
unique_products.to_csv('unified_products.csv', index=False)

# transactions consolidation
df_transactions_csv['data_source'] = 'CSV_s1'
df_transactions_psv['data_source'] = 'PSV_s2'
df_transactions_json['data_source'] = 'JSON_ s3'
df_transactions_xml['data_source'] = 'XML_s4'

combined_transactions = pd.concat([df_transactions_csv, df_transactions_psv, df_transactions_json, df_transactions_xml],ignore_index=True)
print('combined source count:', combined_transactions['data_source'].value_counts())

valid_txns = combined_transactions[combined_transactions['txnno'].notna()]
invalid_txns= len(combined_transactions)- len(valid_txns)

duplicate_txns = valid_txns[valid_txns.duplicated(subset=['txnno'], keep=False)]
txns_conflicts = duplicate_txns.groupby('txnno')['amount'].nunique().gt(1).sum()

unique_transactions = valid_txns.drop_duplicates(subset=['txnno'], keep='first')
merge_transactions = len(valid_txns) - len(unique_transactions)

print('total transactions:', len(combined_transactions),
      'unique transactions:', len(unique_transactions),
      'merge transactions:', merge_transactions,
      'invalid txns:', invalid_txns,
      'txns conflicts:', int(txns_conflicts))
unique_transactions.to_csv('unified_transactions.csv', index=False)




print('-------------Data-quality and referential integrity audit--------------')
cust_df = unique_customers
prod_df = unique_products
txns_df = unique_transactions

# mandatory field
missing_cust = cust_df[cust_df['custno'].isnull()]
missing_prod = prod_df[prod_df['productno'].isnull()]
missing_txns = txns_df[txns_df['txnno'].isnull()]

# identifier uniqueness
duplicate_cust = cust_df[cust_df['custno'].notna() & cust_df['custno'].duplicated(keep=False)]
duplicate_prod = prod_df[prod_df['productno'].notna() & prod_df['productno'].duplicated(keep=False)]
duplicate_txns = txns_df[txns_df['txnno'].notna() & txns_df['txnno'].duplicated(keep=False)]


# invalid age range
age_num = pd.to_numeric(cust_df['age'], errors='coerce')
invalid_age_range = cust_df[(age_num < 0) | (age_num > 100)]

# date validity
Date = pd.to_datetime(txns_df['txndate'], errors='coerce')
invalid_dates = txns_df[txns_df['txndate'].notna() & Date.isna()]

amt_num = pd.to_numeric(txns_df['amount'],errors='coerce')
invalid_amt_type = txns_df[txns_df['amount'].notna() & amt_num.isna()]

# unmatched columns
unmatched_cust_txns = txns_df[
    txns_df['custno'].isin(unique_customers['custno'])== False]
unmatched_txns_prod = txns_df[
    txns_df['productno'].isin(unique_products['productno'])== False]

# negative amount
negative_amt = txns_df[amt_num < 0]
negative_review_df = negative_amt
negative_review_df['severity'] = 'Medium'
negative_review_df['handling_rule'] = 'Flag_for_review'

output = {
    'missing_transactions': len(missing_txns),
    'missing_customers': len(missing_cust),
    'missing_products': len(missing_prod),
    'duplicate_customers': len(duplicate_cust),
    'duplicate_products': len(duplicate_prod),
    'duplicate_transactions': len(duplicate_txns),
    'invalid_age_range': len(invalid_age_range),
    'invalid_dates': len(invalid_dates),
    'unmatched_transactions_cust': len(unmatched_cust_txns),
    'unmatched_transactions_prod': len(unmatched_txns_prod),
    'negative_amount': len(negative_amt)
}

print('output:', output)




quarantine_list = [
    missing_txns,
    missing_cust,
    missing_prod,
    duplicate_cust,
    duplicate_prod,
    duplicate_txns,
    invalid_age_range,
    invalid_dates,
    unmatched_cust_txns,
    unmatched_txns_prod]

quarantine_df = pd.concat(quarantine_list, ignore_index=True).drop_duplicates()
if not quarantine_df.empty:
    if 'data_source' in quarantine_df.columns:
     quarantine_df['data_source'] = quarantine_df['data_source'].fillna('unknown')
    else:
        quarantine_df['data_source'] ='unknown'

quarantine_df['severity'] = 'High'
quarantine_df['handling_rule'] = 'QUARANTINE'
print(f'quarantine_records: {len(quarantine_df)}')
quarantine_df.to_csv('quarantine_list.csv', index=False)

# collect invalid transaction row number
invalid_txns_row = set()
for name, d in [
    ('missing_txns', missing_txns),
    ('duplicate_txns', duplicate_txns),
    ('invalid_amt_type', invalid_amt_type),
    ('invalid_dates', invalid_dates),
    ('unmatched_cust_txns', unmatched_cust_txns),
    ('unmatched_txns_prod', unmatched_txns_prod),]:

    print(name, '-', len(d))
    invalid_txns_row.update(d.index)


clean_txns_df = txns_df.drop(index=invalid_txns_row)
amt =  pd.to_numeric(clean_txns_df['amount'], errors='coerce')
clean_txns_df['review_flag'] = np.where(amt < 0,'NEGATIVE AMOUNT POSSIBLE REFUND', 'OK')
clean_txns_df.to_csv('clean_transactions.csv', index=False)


print('-----------monthly revenue and growth analysis-------------')
df = clean_txns_df
# Currency check
if 'currency' in df.columns:
    currencies = df['currency'].dropna().unique()
    print('currencies:', currencies)
    if len(currencies) > 1:
        print(f'warning: multiple currencies found before combining amounts')
else:
    print('currency column not present in clean_transactions')

# Refund check
eligible_df = df[df['amount'] > 0]
eligible_df['txndate'] = pd.to_datetime(eligible_df['txndate'], errors='coerce')

# invalid or missing row removed
valid_txns = eligible_df.dropna(subset=['txndate', 'amount'])
valid_txns['month'] = valid_txns['txndate'].dt.to_period('M').astype(str)

#  Revenue trend by month, source, and product
group_cols = ['month', 'data_source']
if 'productno' in valid_txns.columns:
    group_cols = group_cols + ['productno']

source_product = valid_txns.groupby(group_cols, dropna=False)['amount'].agg(
    transactions_count='count',  total_revenue='sum').reset_index()

#  Aggregate amount by calendar month
monthly_rev = valid_txns.groupby('month', as_index=False)['amount'].agg(
    transactions_count='count', total_revenue='sum').sort_values('month')

#  Complete monthly calendar
all_months = pd.period_range(monthly_rev['month'].min(), monthly_rev['month'].max(), freq='M').astype(str)
calender_df = pd.DataFrame({'month': all_months})

monthly_df = calender_df.merge(monthly_rev, on='month', how='left')
monthly_df['transactions_count'] = monthly_df['transactions_count'].fillna(0).astype(int)
monthly_df["total_revenue"] = monthly_df["total_revenue"].fillna(0.0)


monthly_df['completeness_flag'] = monthly_df['transactions_count'].apply(
    lambda x: 'CONFIRMED_ZERO' if x == 0 else 'INCOMPLETE_SOURCE_DATA')

# previous & MoM growth
growth_df = monthly_df.sort_values('month').reset_index(drop=True)
growth_df['prev_month_revenue'] = growth_df['total_revenue'].shift(1)

valid_prior = growth_df['prev_month_revenue'].notna() & (growth_df['prev_month_revenue'] != 0)
growth_df['mom_growth_pct'] = np.where(
    valid_prior,((growth_df['total_revenue'] - growth_df['prev_month_revenue']) / growth_df['prev_month_revenue']) * 100,
    np.nan)


print(growth_df[['month',
                 'transactions_count',
                 'total_revenue',
                 'prev_month_revenue',
                 'mom_growth_pct',
                 'completeness_flag']])

source_product.to_csv("revenue_by_source_product.csv", index=False)
growth_df.to_csv('monthly_revenue_growth.csv', index=False)

print(source_product.head())


print('--------RFM customer segmentation----------')
# Exclude refund amount
rfm_df = clean_txns_df[clean_txns_df['amount'] > 0]
rfm_df['txndate'] = pd.to_datetime(rfm_df['txndate'], errors='coerce')

reference_date = rfm_df['txndate'].max() + pd.Timedelta(days=1)

# customer wise RFM
rfm = rfm_df.groupby('custno', as_index=False).agg(
    recency =('txndate', lambda x: (reference_date - x.max()).days),
    frequency = ('txnno', 'nunique'),
    monetary = ('amount', 'sum')
).reset_index()

unique_cust = clean_txns_df[['custno']].drop_duplicates()
rfm = unique_cust.merge(rfm, on='custno', how='left')
rfm['eligible_purchase'] = rfm['frequency'].notna() & (rfm['frequency'] > 0)
rfm['frequency'] = rfm['frequency'].fillna(0).astype(int)
rfm['monetary'] = rfm['monetary'].fillna(0.0)

# RFM Score
rfm['R_score'] = 5 - np.ceil(rfm['recency'].rank(pct=True) * 4).astype(int)
rfm['F_score'] = np.ceil(rfm['frequency'].rank(pct=True) * 4).astype(int)
rfm['M_score'] = np.ceil(rfm['monetary'].rank(pct=True) * 4).astype(int)

# customers segment
def segment(customers):
    if not customers['eligible_purchase']:
      return 'No Purchase'
    elif customers['R_score'] >= 3 and customers['F_score'] >= 3 and customers['M_score'] >= 3:
      return 'Prime Performers'
    elif customers['F_score'] >= 3 and customers['M_score'] >= 3:
        return 'Repeat Buyer'
    elif customers['M_score'] == 1:
        return 'Low Spend'
    else:
        return 'Regular Mix'


rfm['segment'] = rfm.apply(segment, axis=1)

# Final output
final_rfm = rfm[[
    'custno',
    'recency',
    'frequency',
    'monetary',
    'R_score',
    'F_score',
    'M_score',
    'eligible_purchase',
    'segment']]

print(final_rfm.head())
print(final_rfm['segment'].value_counts())
final_rfm.to_csv('final_rfm_segment.csv', index=False)


print('__________customer cohort retention______________')
# Cohort purchase month and customers fist purchase month
df['txndate'] = pd.to_datetime(df['txndate'], errors='coerce')
df['purchase_month'] = df['txndate'].dt.to_period('M')
df['first_purchase_month'] = df.groupby('custno')['purchase_month'].transform('min')

# calculate month offset
purchase_total_month = (df['purchase_month'].dt.year * 12 + df['purchase_month'].dt.month)
first_total_month = (df['first_purchase_month'].dt.year * 12 + df['first_purchase_month'].dt.month)
df['month_gap'] = purchase_total_month - first_total_month

# calculate cohort size
cohort_size = df[df['month_gap'] == 0].groupby('first_purchase_month')['custno'].nunique()

# count active unique customers per cohort and month
monthly_act_cust = df.groupby(['first_purchase_month', 'month_gap'])['custno'].nunique().unstack()

retention_metrix = monthly_act_cust.div(cohort_size, axis=0)

print('cohort_df:',cohort_size)
print('monthly_act_cust:', monthly_act_cust)
print('retention_metrix:', retention_metrix)
cohort_size.to_csv('cohort_size.csv', index=True)


print('____________marker-basket product affinity______________')
if 'basket_id' not in df.columns and 'order_id' not in df.columns:
    print('status: Blocked')
    print('basket_id or order_id column are missing',
          'custno, txndate not used')
else:
    basket_col = 'basket_id' if 'basket_id' in df.columns else 'order_id'
    print('basket_col:', basket_col)

# duplicate product per basket
    baskets = df[[basket_col, 'productno']].dropna().drop_duplicates()
    baskets['productno'] = baskets['productno'].astype(str)

    total_baskets = baskets[basket_col].nunique()
    product_counts = baskets['productno'].value_count()


    pairs = baskets.merge(baskets, on='basket_col', suffixes=('_a', '_b'))
    pairs = pairs[pairs['productno_a'] < pairs['productno_b']]

    pair_df = (
    pairs.groupby(['productno_a', 'productno_b'], index=False)['basket_col'].nunique().rename
    (columns={'basket_col': 'basket_count'}))

# 5. support, confidence, lift
    pair_df['support'] = pair_df['basket_count'] / total_baskets
    pair_df = pair_df[pair_df['support'] >= 0.02]

    count_a = pair_df['productno_a'].map(product_counts)
    count_b = pair_df['productno_b'].map(product_counts)

    pair_df['confidence_a_to_b'] = pair_df['basket_count'] / count_a
    pair_df['confidence_b_to_a'] = pair_df['basket_count'] / count_b
    pair_df['lift'] = pair_df['support'] / ((count_a / total_baskets) * (count_b / total_baskets))


    rank_pair = pair_df.sort_values(by=['lift', 'basket_count'], ascending=False).reset_index(drop=True)



print('-------------Transactions anomaly detections---------------')
if 'currency' not in df.columns:
    df['currency'] = 'Unknown'

df['flag_status'] = 'Normal'
df['reference_group'] = ''
df['threshold'] = ''
df['flag_reason'] = ''

# Malformed
df['amount'] = pd.to_numeric(df['amount'],errors='coerce')
malformed = df['amount'].isna()| (df['amount'] == 0)
df.loc[malformed, 'flag_status'] = 'malformed'
df.loc[malformed, 'flag_reason'] = 'invalid or zero amount'

# Refund negative amount
refund = (df['flag_status'] == 'Normal') & (df['amount'] < 0)
df.loc[refund, 'flag_status'] = 'refund'
df.loc[refund, 'flag_reason'] = 'negative amount treated refund'

# Normal transactions
normal_txns = df[(df['flag_status'] == 'Normal') & (df['amount'] > 0)]

group_col = [col for col in ['data_source', 'currency', 'spendby'] if col in normal_txns.columns]
valid_index = normal_txns.index

if len(group_col) > 0:
   grp_label = normal_txns[group_col].fillna('unknown').astype(str).agg('|'.join, axis=1)
else:
    grp_label = pd.series('All', index=valid_index)

grp_count = normal_txns.groupby(group_col, dropna=False)['amount'].transform('count')
q1 = normal_txns.groupby(group_col, dropna=False)['amount'].transform(
    lambda x: x.quantile(0.25))
q3 = normal_txns.groupby(group_col, dropna=False)['amount'].transform(
    lambda x: x.quantile(0.75))

iqr = q3 - q1
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr

threshold_list = []
for l,h in zip(low,high):
    threshold_list.append(f'{round(l,2)} to {round(h,2)}')

df.loc[valid_index, 'reference_group'] = grp_label
df.loc[valid_index, 'threshold'] = threshold_list

low_sample = grp_count < 25
low_rows = valid_index[low_sample]
df.loc[low_sample, 'flag_status'] = 'fallback_review'
df.loc[low_rows, 'flag_reason'] = 'sample size less than 20'

eligible = low_sample== False
below_check = eligible & (normal_txns['amount'] < low)
above_check = eligible & (normal_txns['amount'] > high)

below_row = valid_index[below_check]
above_row = valid_index[above_check]

df.loc[below_row, 'flag_status'] = 'Flagged'
df.loc[below_row, 'flag_reason']  = 'below lower IQR bound'

df.loc[above_row, 'flag_status'] = 'Flagged'
df.loc[above_row, 'flag_reason']  = 'above upper IQR bound'


flagged_df = df[df["flag_status"] == "Flagged"]
if not flagged_df.empty:
    print(flagged_df[['txnno', 'amount', 'flag_status', 'reference_group', 'threshold', 'flag_reason']])

print('Flag status counts:')
(df['flag_status'].value_counts(dropna=False))

flagged_transactions = df.groupby(['flag_status', 'reference_group', 'threshold'], dropna=False).size().reset_index(name='count)')
print(flagged_transactions)
flagged_transactions.to_csv('flagged_transactions.csv', index=False)



print('------------------------Incremental ingestions and return safety------------------------')
old_txn_file = 'old_transaction_data.csv'

old_txn_cols = ['txnno','data_source','amount', 'spendby', 'qualified_key']

try:
    old_txn_df = pd.read_csv(old_txn_file, dtype=str)
except:
    old_txn_df = pd.DataFrame(columns=old_txn_cols)
print('state_row:', len(old_txn_df))

invalid_rows = df['txnno'].isna() | df['data_source'].isna()
exception_df = df[invalid_rows== True]
new_txn_df = df[invalid_rows== False]

clean_source = new_txn_df['data_source'].astype(str).str.strip()
clean_txnno = new_txn_df['txnno'].astype(str).str.strip()

new_txn_df['qualified_key'] = clean_source+'-'+clean_txnno
new_txn_df = new_txn_df.drop_duplicates(subset=['qualified_key'], keep='last')

old_record = {}
if not old_txn_df.empty:
    keys = old_txn_df['qualified_key'].astype(str).str.strip().tolist()
    amounts = old_txn_df['amount'].astype(str).str.strip().tolist()

    if 'spendby' in old_txn_df.columns:
        spends = old_txn_df['spendby'].astype(str).str.strip().tolist()
    else:
        spends =[''] * len(old_txn_df)

    for key, amount, spend in zip(keys, amounts, spends):
       old_record[key] = {'amount': amount, 'spendby': spend}

Insert = 0
Update = 0
Unchange = 0
new_row = []

v_key = new_txn_df['qualified_key'].astype(str).str.strip()
v_source = new_txn_df['data_source'].astype(str).str.strip()
v_txnno = new_txn_df['txnno'].astype(str).str.strip()
v_amount = new_txn_df['amount'].astype(str).str.strip()

if 'spendby' in new_txn_df.columns:
    v_spend = new_txn_df['spendby'].tolist()
else:
    v_spend = [''] * len(new_txn_df)

for key, source, txnno, amount, spend in zip(v_key, v_source, v_txnno, v_amount, v_spend):
    clean_amount = str(amount).strip()
    clean_spendby = str(spend).strip()

    if key in old_record:
        old_amount = old_record[key]['amount']
        old_spend = old_record[key]['spendby']

        if old_amount != clean_amount or old_spend != clean_spendby:
            match = old_txn_df['qualified_key'].astype(str).str.strip()== key
            old_txn_df.loc[match,'amount']= amount
            if 'spendby' in old_txn_df.columns:
                old_txn_df.loc[match, 'spendby']= spend
            Update+=1
        else:
            Unchange+=1

    else:
        new_row.append({'qualified_key': key,
                                 'data_source': source,
                                 'txnno':txnno,
                                 'amount': amount,
                                 'spendby': spend})
        Insert+=1

if new_row:
    new_df = pd.DataFrame(new_row).reindex(columns=old_txn_cols)
    old_txn_df = pd.concat([old_txn_df, new_df], ignore_index=True)

old_txn_df.to_csv(old_txn_file, index=False)


print('Insert:', Insert, '| Update:', Update, '| Unchange:', Unchange)

print('-----------------Excel interactive sales dashboard-----------------------')
txns = new_txn_df

txns['txndate'] = pd.to_datetime(txns['txndate'])
txns['month'] = txns['txndate'].dt.to_period('M').astype(str)
txns['amount'] = pd.to_numeric(txns['amount'],errors='coerce').fillna(0)

merged_df = txns.merge(cust_df, on='custno', how='left')
merged_df = merged_df.merge(prod_df, on='productno', how='left')

monthly_summary = (merged_df.groupby(['month', 'data_source'], as_index=False).agg(
    total_revenue = ('amount', 'sum'),
    eligible_txns_count = ('txnno', 'count')).sort_values('month'))

print(monthly_summary)

Current_time = str(datetime.datetime.now())
info_df = pd.DataFrame([{'steps': 'Report Time', 'Details': Current_time},
                        {'steps': 'next_step', 'Details': 'Run main.py -> Update data sheet -> Click Refresh All'}])

excel_output = 'sales_review_dashboard.xlsx'
with pd.ExcelWriter(excel_output, engine='openpyxl') as writer:
    merged_df.to_excel(writer, sheet_name='Data', index=False)
    monthly_summary.to_excel(writer, sheet_name='Summary', index=False)
    info_df.to_excel(writer, sheet_name='Dashboard', index=False)

print('Excel file:', excel_output)


print('-----------------Seaborn  customer spending distribution-------------------')
elig_txns = txns[txns['amount'] > 0]
cust_spend = elig_txns.groupby('custno', as_index=False).agg(
    total_spend = ('amount', 'sum'),
    txn_count = ('txnno', 'count'))

cust_details = cust_df[['custno', 'age', 'profession']].drop_duplicates(subset=['custno'])

df_cust = cust_spend.merge(cust_details, on='custno', how='left')

print('total_customer:',len(df_cust))
print('customer per on row:', len(df_cust) == df_cust['custno'].nunique())
print('missing value in age and profession')
print(df_cust[['age', 'profession']].isna().sum())
print(df_cust.head())
print('age min & max:', df_cust['age'].min(),'-', df_cust['age'].max())

age_bins = [0, 25, 35, 45, 60, 100]
age_labels = ['18-25', '26-35', '36-45', '46-60', '60+']

df_cust['age_band'] = pd.cut(df_cust['age'], bins=age_bins, labels=age_labels)

print('age band count:', df_cust['age_band'].value_counts().sort_index())
print('profession_count:', df_cust['profession'].value_counts())

summary_age = df_cust.groupby('age_band', observed=False)['total_spend'].agg(
    count='count', min='min', max='max', sum='sum')
print('summary_age band:',summary_age)

summary_proof = df_cust.groupby('profession', observed=False)['total_spend'].agg(
    count='count', min='min', max='max', sum='sum')
print('summary profession:',summary_proof)



# Hisplot - total spend
plt.figure(figsize=(7,4))
sns.histplot(data=df_cust, x='total_spend', bins=30, kde=True)
plt.title(f'Customer Total Spend Distribution (n= {len(df_cust)} customer)')
plt.xlabel('Total Spend Per Customers (INR)')
plt.ylabel('Number of customer (count)')
plt.tight_layout()
plt.savefig('spend_distribution_histplot.png', dpi=300, bbox_inches='tight')
plt.show()
plt.close()


# Boxplot - age band
plt.figure(figsize=(7,4))
sns.boxplot(data=df_cust, x='age_band', y='total_spend', order =age_labels)
plt.title(f'Total Spend By Age Band (n= {len(df_cust)} customer)')
plt.xlabel('Age Band')
plt.ylabel('Total Spend Per Customer (INR)')
plt.tight_layout()
plt.savefig('spend_by_age_band_boxplot.png', dpi=300, bbox_inches='tight')
plt.show()
plt.close()

# Plot 3 Boxplot- Profession
plt.figure(figsize=(7,4))
sns.boxplot(data=df_cust, x='profession', y='total_spend')
plt.title(f'Total Spend By Profession (n= {len(df_cust)} customer)')
plt.xlabel('Profession')
plt.ylabel('Total Spend Per Customer (INR)')
plt.tight_layout()
plt.savefig('spend_by_profession_boxplot.png', dpi=300, bbox_inches='tight')
plt.show()

print('--------------------Seaborn cohort retention heatmap----------------------------')
pct_mat = monthly_act_cust.div(cohort_size, axis=0) * 100

last_month = pd.Period(str(txns['purchase_month'].dropna().max()), freq='M')

for c_month in pct_mat.index:
    month = pd.Period(str(c_month), freq='M')
    max_gap = (last_month.year - c_month.year) * 12 + (last_month.month - c_month.month)

    for gap in pct_mat.columns:
        if int(gap) > max_gap:
            pct_mat.loc[c_month, gap] = np.nan

Sorted_cohort_size = cohort_size.reindex(monthly_act_cust.index)

has_extra = False
for col in monthly_act_cust.columns:
    if (monthly_act_cust[col] > Sorted_cohort_size).any():
        has_extra = True
        break
assert not has_extra,'Active customer should exceed cohort size'

print('monthly_act_cust:',monthly_act_cust)
print('pct_mat shape:', pct_mat.shape)
print(pct_mat)
print('Customer retention (active customer), not revenue retention')
print(f'Observed up to {last_month}; future/incomplete month are NaN')

y_labels = [f'{m} (n={int(Sorted_cohort_size.loc[m])})' for m in pct_mat.index]

plt.figure(figsize=(8,4))
sns.heatmap(pct_mat, annot=True, fmt='.1f', vmin=0, vmax=100)
plt.yticks(ticks=np.arange(len(y_labels)) + 0.5, labels=y_labels, rotation=0)
plt.title('Cohort Retention (%) - Pre-start history unknown; future/incomplete month= NaN')
plt.xlabel('Month Gap')
plt.ylabel('Cohort (n=size)')
plt.tight_layout()
plt.savefig('cohort_retention_heatmap.png', dpi=300, bbox_inches='tight')
plt.show()
plt.close()

print('-------------------Matplotlib monthly revenue and growth report------------------')
plot_df = growth_df.copy()
plot_df['month_dt'] = pd.to_datetime(plot_df['month'] + '-01')
plot_df = plot_df.sort_values('month_dt')

# Monthly revenue:
plt.figure(figsize=(7,4), dpi=80)
plt.subplot(2,1,1 )
plt.plot(plot_df['month_dt'], plot_df['total_revenue'], marker='o')
plt.title('Monthly Revenue and Mom Growth')
plt.ylabel('Total Revenue (INR)')
plt.grid(True)

for i in plot_df.index:
    if plot_df.loc[i, 'completeness_flag'] != 'COMPLETE':
        plt.text(plot_df.loc[i, 'month_dt'],
                 plot_df.loc[i, 'total_revenue'],
                 plot_df.loc[i, 'completeness_flag'])

# MoM growth:
plt.subplot(2,1,2)
plt.bar(plot_df['month'], plot_df['mom_growth_pct'], width=0.5)
plt.axhline(0,color='black', linewidth=1)
plt.xlabel('Month')
plt.ylabel('Mom growth (%)')
plt.grid(True)

plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig('revenue_growth_plot.png', dpi=300, bbox_inches='tight')
plot_df.drop(columns=['month_dt']).to_csv('monthly_aggregate.csv', index=False)
plt.show()
plt.close()



negative_rev_month = (plot_df['total_revenue'] < 0).sum()
missing_growth_months = plot_df['mom_growth_pct'].isna().sum()

print(plot_df[['month', 'total_revenue', 'mom_growth_pct', 'completeness_flag']])
print(f'negative_rev_month: {negative_rev_month}')
print(f'missing_growth_months: {missing_growth_months}')

print('---------------Matplotlib transaction anomaly review-------------------')

df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
df['txndate'] = pd.to_datetime(df['txndate'], errors='coerce')

review_only = df[(df['flag_status'] != 'malformed') & (df['flag_status'] !='refund') & (df['amount']> 0) & (df['txndate'].notna())]

top_group = review_only['reference_group'].value_counts().index[0]
group_data = review_only[review_only['reference_group']== top_group]

valid_threshold = group_data['threshold'].dropna()
min_limit = None
max_limit = None
if not valid_threshold.empty:
    thresh_text = str(valid_threshold.iloc[0])
    if ' to ' in thresh_text:
      low_str, high_str = thresh_text.split(' to ')
      min_limit = float(low_str)
      max_limit = float(high_str)

group_data['flag_reason'] = ''
if min_limit is not None:
    group_data.loc[group_data['amount'] < min_limit, 'flag_reason'] += f'Below min ({min_limit});'
if max_limit is not None:
    group_data.loc[group_data['amount'] > max_limit, 'flag_reason'] += f'Above max ({max_limit});'

group_data['flag_reason'] = group_data['flag_reason'].str.strip(';')

normal_txn = group_data[group_data['flag_reason'] == '']
flagged_txn = group_data[group_data['flag_reason'] != '']

# Scatterplot
plt.figure(figsize=(7,4))
plt.scatter(normal_txn['txndate'], normal_txn['amount'],  marker='o', label=' Normal Review')
plt.scatter(flagged_txn['txndate'], flagged_txn['amount'], marker='^', label=' Flageed Review')
if min_limit is not None:
    plt.axhline(min_limit, color='orange', linestyle='--', label=f'min limit ({min_limit}')
if max_limit is not None:
    plt.axhline(max_limit, color='orange', label=f'max limit ({max_limit}')

plt.title(f'Transaction Amount vs Date ({top_group}')
plt.xlabel('Transaction Date')
plt.ylabel('Amount')
plt.xticks(rotation=30, ha='right')
plt.legend()
plt.tight_layout()
plt.savefig('transaction_amount_versus_date_scatter_plot.png',dpi=300, bbox_inches='tight')
plt.show()
plt.close()


# Histplot
plt.figure(figsize=(7,4))
plt.hist(group_data['amount'], bins=30, alpha=0.7, edgecolor='black', label='Amount Distribution')
if min_limit is not None:
    plt.axvline(min_limit, color='red', linestyle='--', label=f'min limit ({min_limit}' )
if max_limit is not None:
    plt.axvline(max_limit, color='red', linestyle='--', label=f'max limit ({max_limit}')

plt.title(f'amount Distribution ({top_group}')
plt.xlabel('Amount')
plt.ylabel('Transactions Count')
plt.legend()
plt.tight_layout()
plt.savefig('amount_distribution_hist.png', dpi=300, bbox_inches='tight')
plt.show()
plt.close()

# Exception table
exception_col = [c for c in ['txndate', 'reference_group', 'amount', 'flag_status'] if c in group_data.columns]
exception_table = group_data.loc[group_data['flag_reason'] != '', exception_col].reset_index(drop=True)
print(exception_table)

