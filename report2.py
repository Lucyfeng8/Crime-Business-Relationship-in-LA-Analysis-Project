"""
Jingwen Feng & Yachen Li
CSE 163 AH
This file contains all the visualizations and analysis for the final project
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import geopandas as gpd
import report1


def plot_crime_count(tracts: gpd.GeoDataFrame) -> None:
    """
    Givne the tracts dataset as GeoDataFrame, plot the crime count
    by census tract for los angelas
    """

    fig, ax = plt.subplots()

    tracts.plot(column="crime_count", legend=True, ax=ax)
    plt.title("Crime Counts by Census Tract for Los Angelas")
    plt.show()


def plot_business_count(tracts: gpd.GeoDataFrame) -> None:
    """
    Given the tracts dataset as GeoDataFrame, plot the business count
    by census tract for los angelas
    """

    fig, ax1 = plt.subplots()

    tracts.plot(column="business_count", legend=True, ax=ax1)
    plt.title("Business Counts by Census Tract for Los Angelas")
    plt.show()


def plot_joint_bc(tracts) -> None:
    """
    Given the tracts dataset as GeoDataFrame, plot the joint crime
    and business count heat map
    """

    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    tracts.plot(
        column='joint_intensity',
        cmap='Blues',
        linewidth=0.5,
        edgecolor='gray',
        ax=ax
    )

    smap = plt.cm.ScalarMappable(
        cmap='Blues',
        norm=plt.Normalize(
            vmin=tracts['joint_intensity'].min(),
            vmax=tracts['joint_intensity'].max()
        )
    )
    smap.set_array([])
    cbar = fig.colorbar(smap, ax=ax)
    cbar.set_label('Joint Intensity (crime * business)')
    ax.axis('off')
    plt.title("Crime vs Business Count Heatmap (Continuous)")
    plt.show()


def plot_lm_bc(tracts: gpd.GeoDataFrame) -> None:
    """
    Givne the tracts dataset as GeoDataFrame, show relationship
    between business count and crime count, plot a scatter plot
    and a linear regression plot on one figure
    """

    plt.figure(figsize=(8, 6))

    sns.scatterplot(
        data=tracts,
        x='log_business',
        y='log_crime',
        color='red',
        alpha=0.6
    )

    sns.regplot(
        data=tracts,
        x='log_business',
        y='log_crime',
        scatter=False,
        color='blue',
        line_kws={'linewidth': 2}
    )

    plt.title("Relationship Between Business Density and Crime Counts")
    plt.xlabel("Log(Business Count + 1)")
    plt.ylabel("Log(Crime Count + 1)")
    plt.show()


def top_10_ctc(top_10_crimes: pd.DataFrame) -> None:
    """
    Givne the top 10 crime dataset as DataFrame, plot a bar chart for the
    top 10 crime type for dense business area
    """

    plt.figure(figsize=(10, 6))
    plt.bar(top_10_crimes['CRIME_TYPE'], top_10_crimes['crime_count'],
            color='skyblue')
    plt.xticks(rotation=45, ha='right')
    plt.xlabel("Crime Type")
    plt.ylabel("Number of Crimes")
    plt.title("Top 10 Crime Types in Top 5% Business Areas")
    plt.tight_layout()
    plt.show()


def plot_crime_hour_dl(list1: list[int], list2: list[int]) -> None:
    '''
    Takes in two list of hours and plots the crime hour distribution
    for dense business area and least dense business area.
    '''

    dense_counts = pd.Series(list1).value_counts().sort_index()
    least_counts = pd.Series(list2).value_counts().sort_index()

    least_peak_hour = least_counts.idxmax()
    dense_peak_hour = dense_counts.idxmax()
    plt.figure(figsize=(12, 6))
    x = np.arange(24)
    width = 0.35

    ax1 = plt.bar(x - width/2, least_counts.values, width, color=[
        'red' if t == least_peak_hour else 'black'
        for t in least_counts.index], label='Least Dense')
    ax2 = plt.bar(x + width/2, dense_counts.values, width, color=[
        'yellow' if t == dense_peak_hour else 'gray'
        for t in dense_counts.index], label='Dense')

    ax1.patches[least_peak_hour].set_label('Least Dense Peak Hour')
    ax2.patches[dense_peak_hour].set_label('Dense Peak Hour')

    plt.xticks(x)
    plt.xlabel("Hour")
    plt.ylabel("Crime Count")
    plt.title("Crime Hour Distribution: Dense vs Least Dense Areas")
    plt.legend()
    plt.show()


def plot_crime_count_B_type(df: pd.DataFrame, most_crime_type: str) -> None:
    '''
    Takes in a dataset as DataFrame and plots graph
    which is about the number of crime of each business
    type.
    '''

    df_sorted = df.sort_values(by="crime_count", ascending=False)
    plt.figure(figsize=(10, 6))
    plt.bar(df_sorted['Short_Desc'], df_sorted['crime_count'],
            color=['red' if t == most_crime_type else '#0D285E'
                   for t in df_sorted['Short_Desc']])

    plt.xlabel("Business Type")
    plt.ylabel("Crime Count")
    plt.title("Crime Count per Business Type")
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()


def main():

    DATA1 = "Final Project/data/Listing_of_Active_Businesses.csv"
    DATA2 = "Final Project/data/Crime_Data_from_2020_to_2024.csv"
    DATA3 = "tl_2020_06_tract/tl_2020_06_tract.shp"
    DATA4 = "Final Project/Sector_Definitions.csv"

    business = pd.read_csv(DATA1)
    crime = pd.read_csv(DATA2)
    tracts = gpd.read_file(DATA3)
    naics = pd.read_csv(DATA4)

    print(crime[["LAT", "LON", "Crm Cd Desc", "TIME OCC"]].isna().sum())
    print(business[["LOCATION", "NAICS"]].isna().sum())

    df = report1.CleanUp(crime, business, tracts, naics)
    naics = df.clean_sector()
    business = df.clean_business()
    crime = df.clean_crime()
    tracts = df.clean_tracts()
    crime_joined = df.get_crime_joined()
    top_crime_counts = df.find_top_crime_db()
    df.business_count()

    plot_crime_count(tracts)
    plot_business_count(tracts)
    plot_joint_bc(tracts)
    plot_lm_bc(tracts)

    top_10_crimes = top_crime_counts.head(10)
    print(top_10_crimes)

    top_10_ctc(top_10_crimes)

    top10_dense = df.top_10_dense_business()
    top10_least_dense = df.top_10_least_business()

    df.crime_near_business()
    crime_near_dense_hours = df.get_crime_hours_near_business_subset(
        top10_dense,  crime_joined)
    crime_near_least_dense_hours = df.get_crime_hours_near_business_subset(
        top10_least_dense, crime_joined)

    crime_counts_per_type = df.crime_counts_per_type_busi()
    most_crime_type = crime_counts_per_type.loc[crime_counts_per_type[
        'crime_count'].idxmax(), 'Short_Desc']
    dense_peak_hour = pd.Series(crime_near_dense_hours).value_counts().idxmax()
    least_dense_peak_hour = pd.Series(
        crime_near_least_dense_hours).value_counts().idxmax()

    print(('the most popular time of crime event in least dense'
           'buinsees area:'), least_dense_peak_hour)
    print('the most popular time of crime event in dense buinsees area :',
          dense_peak_hour)

    plot_crime_hour_dl(crime_near_dense_hours, crime_near_least_dense_hours)
    plot_crime_count_B_type(crime_counts_per_type, most_crime_type)

    print(crime_counts_per_type.sort_values(by="crime_count", ascending=False))


if __name__ == '__main__':
    main()
