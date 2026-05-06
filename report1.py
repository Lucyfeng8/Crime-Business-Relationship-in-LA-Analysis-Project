"""
Jingwen Feng & Yachen Li
CSE 163 AH
This file contains all the data processing functions for the final project
"""

import pandas as pd
import ast
import geopandas as gpd
import numpy as np


def categorize_crime(x: str) -> str:
    """
    This function takes a string of crime name and
    returns a general category based on keywords
    found in the description.
    """
    x = x.lower()

    if (
        "theft" in x or "stolen" in x or "shoplifting" in x or
        "bunco" in x or "embezzlement" in x or
        "pickpocket" in x or "forgery" in x or "bunco" in x or
        "unauthorized computer access" in x or
        "fraud" in x or "snatching" in x
    ):
        return "Theft-related"

    elif "assault" in x or "battery" in x:
        return "Assault-related"

    elif "burglary" in x:
        return "Burglary-related"

    elif "vandalism" in x:
        return "Vandalism"

    elif "robbery" in x:
        return "Robbery-related"

    elif "threat" in x or "lewd" in x:
        return "Threats"

    elif (
        "weapon" in x or "brandish" in x or
        "firearm" in x or "gun" in x or
        "shots" in x or "fired" in x
    ):
        return "Weapons-related"

    elif "trespass" in x:
        return "Trespassing"

    elif (
        "restraining" in x or "court" in x or
        "intimate partner" in x or
        "registrant" in x
    ):
        return "Court-related"

    elif "rape" in x or "sexual" in x or "exposure" in x or "pimp" in x:
        return "Sex-related"

    elif "arson" in x:
        return "Arson"

    elif (
        "police" in x or "arrest" in x
    ):
        return "Justice-related"

    elif (
        "failure to yield" in x or "traffic" in x or
        "dui" in x or "run" in x or "driving" in x
    ):
        return "Traffic-related"

    elif "disturbing" in x or "dumping" in x:
        return "Public Order"

    elif "homicide" in x or "kidnapping" in x or "imprisonment" in x:
        return "Severe Violent Crime"

    elif "child" in x:
        return "Child-related"

    else:
        return "Other"


class CleanUp:
    """
    Perform all the data processing for the project
    """

    def __init__(self, crime: pd.DataFrame, business: gpd.GeoDataFrame,
                 tracts: pd.DataFrame, naics: pd.DataFrame):
        """
        Initialize the four needed data frame as crime, business, tracts
        and naics
        """

        self.crime = crime
        self.business = business
        self.tracts = tracts
        self.naics = naics
        self.LA_LAT_MIN, self.LA_LAT_MAX = 33.5, 34.5
        self.LA_LON_MIN, self.LA_LON_MAX = -118.9, -117.6

    def clean_sector(self):
        """
        Given all the informations of field in the class,
        returns a new DataFrame which is the cleaned
        version of the DataFrame of naics, which
        contains the short description of each business type.
        """

        short_names = {
            "Agriculture, Forestry, Fishing and Hunting": "Agriculture",
            "Mining, Quarrying, and Oil and Gas Extraction": "Mining",
            "Professional, Scientific, and Technical Services":
            "Scientific Services",
            ("Administrative and Support and Waste Management "
             "and Remediation Services"): "Administrative",
            "Management of Companies and Enterprises": "Management",
            "Real Estate and Rental and Leasing": "Real Estate",
            "Other Services (except Public Administration)": "Other Services",
            "Public Administration (not covered in economic census)":
            "Public Admin",
            "Arts, Entertainment, and Recreation": "Arts/Rec",
            "Accommodation and Food Services": "Accommodation",
            "Health Care and Social Assistance": "Health Care",
            "Transportation and Warehousing": "Transportation",
            "Finance and Insurance": "Finance",
            "Educational Services": "Education",
        }

        self.naics['Short_Desc'] = self.naics['Description'].map(
            short_names).fillna(self.naics['Description'])

        return self.naics

    def clean_business(self) -> gpd.GeoDataFrame:
        """
        Given all the informations of field in the class, return a cleaned
        business data frame as GeoDataFrame
        """

        self.business['Type'] = self.business['NAICS'].astype(str).str[:2]

        self.business = self.business.merge(self.naics[[
            'Sector', 'Short_Desc']],
                                            left_on='Type',
                                            right_on='Sector',
                                            how='left')
        self.business = self.business.drop(columns='Sector')
        self.business = self.business[self.business['Type'] != '99']

        self.business = self.business.dropna(subset=["LOCATION"])
        self.business["LOCATION"] = self.business[
            "LOCATION"].apply(ast.literal_eval)
        self.business["LAT"] = self.business["LOCATION"].apply(lambda x: x[0])
        self.business["LON"] = self.business["LOCATION"].apply(lambda x: x[1])

        self.business = self.business.dropna(subset=["LAT", "LON"])

        self.business = self.business[
            self.business["LAT"].between(self.LA_LAT_MIN, self.LA_LAT_MAX) &
            self.business["LON"].between(self.LA_LON_MIN, self.LA_LON_MAX)
        ]

        self.business["LOCATION START DATE"] = pd.to_datetime(self.business[
            "LOCATION START DATE"])
        business_2020 = self.business[self.business[
            "LOCATION START DATE"].dt.year <= 2020]

        self.business_gdf = gpd.GeoDataFrame(
            business_2020,
            geometry=gpd.points_from_xy(business_2020["LON"],
                                        business_2020["LAT"]), crs="EPSG:4326"
        )

        return self.business_gdf

    def clean_crime(self) -> gpd.GeoDataFrame:
        """
        Given all the informations of field in the class, return a cleaned
        crime data frame as GeoDataFrame
        """

        LA_LAT_MIN, LA_LAT_MAX = 33.5, 34.5
        LA_LON_MIN, LA_LON_MAX = -118.9, -117.6
        crime = self.crime.dropna(subset=["LAT", "LON"])

        crime = crime[
            crime["LAT"].between(LA_LAT_MIN, LA_LAT_MAX) &
            crime["LON"].between(LA_LON_MIN, LA_LON_MAX)
        ]

        crime['DATE OCC'] = pd.to_datetime(
            crime['DATE OCC'].str.extract(r'(\d{1,2}/\d{1,2}/\d{4})')[0]
            )

        crime_2020 = crime[crime["DATE OCC"].dt.year == 2020].copy()
        crime_2020["CRIME_TYPE"] = crime_2020["Crm Cd Desc"].fillna("").apply(
            categorize_crime)

        crime_2020['TIME_str'] = crime_2020['TIME OCC'].astype(str
                                                               ).str.zfill(4)

        crime_2020.loc[:, "hour"] = crime_2020["TIME_str"].str[:2].astype(int)
        crime_2020['minute'] = crime_2020['TIME_str'].str[2:].astype(int)

        self.crime_gdf = gpd.GeoDataFrame(
            crime_2020,
            geometry=gpd.points_from_xy(crime_2020["LON"], crime_2020["LAT"]),
            crs="EPSG:4326"
        )
        return self.crime_gdf

    def clean_tracts(self) -> gpd.GeoDataFrame:
        """
        Given all the informations of field in the class, return a cleaned
        tracts data frame as GeoDataFrame
        """

        tracts = self.tracts[self.tracts["COUNTYFP"] == "037"]

        tracts = tracts.to_crs("EPSG:4326")

        self.crime_joined = gpd.sjoin(
            self.crime_gdf,
            tracts[['GEOID', 'geometry']],
            how="left",
            predicate="within"
        )

        crime_counts = self.crime_joined.groupby("GEOID").size().reset_index(
            name="crime_count")

        crime_mode = (
            self.crime_joined.groupby(['GEOID', 'CRIME_TYPE'])
            .size()
            .reset_index(name='count')
        )
        most_popular_crime = (
            crime_mode.loc[crime_mode.groupby('GEOID')['count'].idxmax()]
            [['GEOID', 'CRIME_TYPE']]
        )

        tracts = tracts[['GEOID', 'geometry']].merge(
            crime_counts, on='GEOID', how='left'
            ).merge(
            most_popular_crime, on='GEOID', how='left'
        )

        business_joined = gpd.sjoin(self.business_gdf, tracts, how="left",
                                    predicate="within")
        business_counts = business_joined.groupby("GEOID").size().reset_index(
            name="business_count")
        self.tracts = tracts.merge(business_counts, on="GEOID", how="left")

        self.tracts['log_business'] = np.log1p(self.tracts['business_count'])
        self.tracts['log_crime'] = np.log1p(self.tracts['crime_count'])
        crime_norm = (self.tracts['crime_count'] - self.tracts[
            'crime_count'].min()) / (self.tracts[
                'crime_count'].max() - self.tracts['crime_count'].min())
        business_norm = (self.tracts['business_count'] - self.tracts[
            'business_count'].min()) / (self.tracts[
                'business_count'].max() - self.tracts['business_count'].min())

        self.tracts['joint_intensity'] = crime_norm * business_norm

        return self.tracts

    def get_crime_joined(self) -> gpd.GeoDataFrame:
        """
        Given all the informations of field in the class, get and return the
        value of the crime_joined filed in the class as a GeoDataFrame
        """

        return self.crime_joined

    def crime_near_business(self) -> gpd.GeoDataFrame:
        """
        Given all the informations of field in the class, for every bsuiness
        find the crime count around it within 1km, return the modify
        GeoDataFrame
        """

        self.crime_gdf = self.crime_gdf.to_crs(3310)
        self.tracts = self.tracts.to_crs(3310)
        self.business_gdf = self.business_gdf.to_crs(3310)

        self.crime_near_busi = gpd.sjoin_nearest(
            self.crime_gdf,
            self.business_gdf,
            how="inner",
            max_distance=1000,
            distance_col="dist"
        )
        return self.crime_near_busi

    def business_count(self) -> pd.DataFrame:
        """
        Given all the informations of field in the class, for each
        location, find how many business are close the location
        and return the DataFrame which contains longitude,
        latitude and the number of business.
        """

        self.business_gdf['LAT_round'] = self.business_gdf['LAT'].round(4)
        self.business_gdf['LON_round'] = self.business_gdf['LON'].round(4)
        self.business_counts = self.business_gdf.groupby([
            'LAT_round', 'LON_round']).size().reset_index(
                name='business_count')
        return self.business_counts

    def top_10_dense_business(self) -> pd.DataFrame:
        """
        Given all the informations of field in the class,
        filter out top 10 dense buiness from the previous DataFrame
        and returns the filtered DataFrame
        """

        top10_dense = self.business_counts.sort_values(
            by='business_count', ascending=False).head(10)
        return top10_dense

    def top_10_least_business(self) -> pd.DataFrame:
        """
        Given all the informations of field in the class,
        filter out top 10 least dense buiness from the
        previous DataFrame and returns the filtered DataFrame.
        """

        top10_least_dense = self.business_counts.sort_values(
            by='business_count', ascending=True).head(10)
        return top10_least_dense

    def crime_counts_per_type_busi(self) -> pd.DataFrame:
        """
        Given all the informations of field in the class,
        for each type of business, find the number of crime
        event of each type of business and returns the DataFrame
        contains these information.
        """

        crime_counts_per_type = (self.crime_near_busi.groupby(
            'Short_Desc')['Crm Cd Desc']
            .count()
            .reset_index(name='crime_count'))

        return crime_counts_per_type

    def find_top_crime_db(self) -> pd.DataFrame:
        """
        Given all the informations of field in the class, find the top 5
        percent dense business area by census tracts, then collect the crime
        type count for those census tract, and return the count  as a data
        frame in decending order
        """

        threshold = self.tracts['business_count'].quantile(0.95)

        top_business_tracts = self.tracts[self.tracts['business_count'
                                                      ] >= threshold]
        top_crimes = self.crime_joined[self.crime_joined['GEOID'].isin(
            top_business_tracts['GEOID'])]

        top_crime_counts = (
            top_crimes['CRIME_TYPE']
            .value_counts()
            .reset_index()
            .rename(columns={'index': 'CRIME_TYPE', 'CRIME_TYPE': 'count'})
        )

        top_crime_counts = top_crimes['CRIME_TYPE'
                                      ].value_counts().reset_index()
        top_crime_counts.columns = ['CRIME_TYPE', 'crime_count']
        return top_crime_counts

    def get_crime_hours_near_business_subset(self, business_subset, crime_gdf,
                                             total: float = 0.01) -> list:
        """
        Given all the informations of field in the class,
        for each business, find the crime event occuring
        near each business area which is dense and least
        deanse and returns a list of hour of nearby crime
        event.
        """

        crime_hours = []

        for _, row in business_subset.iterrows():
            lat = row['LAT_round']
            lon = row['LON_round']

            nearby_crimes = crime_gdf[
                (abs(crime_gdf['LAT'] - lat) < total) &
                (abs(crime_gdf['LON'] - lon) < total)
            ]

            if not nearby_crimes.empty:
                crime_hours.extend(nearby_crimes['hour'])

        return crime_hours
