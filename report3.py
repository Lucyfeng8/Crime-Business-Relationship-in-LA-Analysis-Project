"""
Jingwen Feng & Yachen Li
CSE 163 AH
This file contains all the result validity test for the final project
"""

import pandas as pd
import numpy as np
import geopandas as gpd
import statsmodels.stats.proportion as smp
import statsmodels.formula.api as smf
import statsmodels.api as sm
import report1

business = pd.read_csv("Final Project/data/Listing_of_Active_Businesses.csv")
crime = pd.read_csv("Final Project/data/Crime_Data_from_2020_to_2024.csv")
tracts = gpd.read_file("tl_2020_06_tract/tl_2020_06_tract.shp")
naics = pd.read_csv("Final Project/Sector_Definitions.csv")

df = report1.CleanUp(crime, business, tracts, naics)
df.clean_sector()
business = df.clean_business()
crime = df.clean_crime()
tracts = df.clean_tracts()
crime_joined = df.get_crime_joined()
crime_near_busi = df.crime_near_business()
top_crime_counts = df.find_top_crime_db()


business = business[business['NAICS'].notna()]
crime = crime[crime['Crm Cd Desc'].notna()]
business_counts = df.business_count()
top10_dense = df.top_10_dense_business()
top10_least_dense = df.top_10_least_business()
crime_near_dense_hours = df.get_crime_hours_near_business_subset(
    top10_dense, crime)
crime_near_least_dense_hours = df.get_crime_hours_near_business_subset(
    top10_least_dense, crime)

model = smf.ols("log_crime ~ log_business", data=tracts).fit()
print(model.summary())

observed = top_crime_counts['crime_count'].values
total = observed.sum()
n_categories = len(observed)

expected_prop = np.full(n_categories, 1/n_categories)

chi2_stat, p_value, df = smp.proportions_chisquare(count=observed, nobs=total,
                                                   value=expected_prop)
print(f"\nChi-square statistic: {chi2_stat}")
print(f"P-value: {p_value}\n")

dense_counts = pd.Series(crime_near_dense_hours).value_counts().reindex(
    range(24), fill_value=0)
least_counts = pd.Series(crime_near_least_dense_hours).value_counts().reindex(
    range(24), fill_value=0)

table = pd.DataFrame({
    "Dense": dense_counts,
    "Least Dense": least_counts
})

table_array = table.values

res = sm.stats.Table(table_array).test_nominal_association()

print("Chi-square statistic:", res.statistic)
print("p-value:", res.pvalue)

crime_near_busi = crime_near_busi.reset_index(drop=True)
table = pd.crosstab(crime_near_busi['Short_Desc'], crime_near_busi[
    'Crm Cd Desc'])

table_array = table.values

res = sm.stats.Table(table_array).test_nominal_association()

print("Chi-square statistic:", res.statistic)
print("p-value:", res.pvalue)
