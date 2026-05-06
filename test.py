"""
Jingwen Feng & Yachen Li
CSE 163 AH
This file contains all the test function for the final project
"""

import pandas as pd
import report1


def test_categorize_crime(df_test_crime: pd.DataFrame,
                          df_test_crime_2) -> None:
    """
    Takes in two test DataFrames
    and tests the categorize_crime function
    in report1.py.
    """
    df_test_crime_type = pd.Series(['Theft-related', "Assault-related",
                                    "Vandalism", "Burglary-related"])
    df_test_crime_type_2 = pd.Series(["Vandalism", "Assault-related",
                                      "Weapons-related"])

    assert df_test_crime['Crm Cd Desc'].apply(
            report1.categorize_crime).equals(df_test_crime_type)
    assert df_test_crime_2['Crm Cd Desc'].apply(
            report1.categorize_crime).equals(df_test_crime_type_2)

    print("categorize_crime passed!")


def test_clean_sector(test_sector: pd.DataFrame) -> None:
    """
    Takes in a test DataFrame and
    tests the clean_sector function in report1.py.
    """

    obj = report1.CleanUp(None, None, None, test_sector)

    result = obj.clean_sector()

    assert result.loc[0, "Short_Desc"] == "Finance"
    assert result.loc[1, "Short_Desc"] == "Education"
    assert result.loc[2, "Short_Desc"] != "Arts"

    print("clean_sector passed!")


def test_clean_business(test_business: pd.DataFrame,
                        naics_test: pd.DataFrame) -> None:
    """
    Takes in two test DataFrames
    and tests the clean_business function
    in report1.py.
    """

    obj = report1.CleanUp(
        crime=None,
        business=test_business,
        tracts=None,
        naics=naics_test
    )
    result = obj.clean_business()

    assert len(result) == 2, f"Expected 2 rows, got {len(result)}"
    assert set(result['Type']) == {'54', '45'}
    assert (result.loc[result['Type'] == '54', 'Short_Desc'] ==
            "Scientific Services").all()
    assert (result.loc[result['Type'] == '45', 'Short_Desc'] ==
            "Retail Trade").all()
    assert result['LAT'].between(obj.LA_LAT_MIN, obj.LA_LAT_MAX).all()
    assert result['LON'].between(obj.LA_LON_MIN, obj.LA_LON_MAX).all()
    assert all(result.geometry.notnull())
    assert result['LOCATION START DATE'].dt.year.max() <= 2020

    print("clean_business test passed!")


def test_clean_crime(test_crime: pd.DataFrame) -> None:
    """
    Takes in a test DataFrame and
    test clean_crime function in report1.py.
    """
    obj = report1.CleanUp(crime=test_crime, business=None,
                          tracts=None, naics=None)
    crime_gdf = obj.clean_crime()

    expected_types = ["Theft-related", "Assault-related", "Vandalism"]
    row0 = crime_gdf.iloc[0]

    assert crime_gdf['LAT'].between(33.5, 34.5).all()
    assert crime_gdf['LON'].between(-118.9, -117.6).all()
    assert all(crime_gdf['DATE OCC'].dt.year == 2020)

    for t in crime_gdf['CRIME_TYPE']:
        assert t in expected_types

    assert row0['hour'] == 8
    assert row0['minute'] == 45

    assert all(crime_gdf.geometry.notnull())

    print("clean_crime test passed!")


def test_get_crime_hours_near_business_subse(business_subset: pd.DataFrame,
                                             crime_gdf: pd.DataFrame) -> None:
    """
    Takes in two test DataFrames and
    tests the get_crime_hours_near_business_subset function
    in report1.py.
    """
    business_subset['LAT_round'] = business_subset['LAT_round'].astype(float)
    business_subset['LON_round'] = business_subset['LON_round'].astype(float)
    crime_gdf['LAT'] = crime_gdf['LAT'].astype(float)
    crime_gdf['LON'] = crime_gdf['LON'].astype(float)

    obj = report1.CleanUp(crime=None, business=None, tracts=None, naics=None)

    result_hours = obj.get_crime_hours_near_business_subset(
        business_subset, crime_gdf, total=0.01
    )

    expected_hours = [8, 14]

    assert sorted(set(result_hours)) == sorted(expected_hours), \
        f"Got {result_hours}"

    print("get_crime_hours_near_business_subset test passed!")


def main():

    df_test_crime = pd.DataFrame({'Crm Cd Desc': [
        "THEFT OF IDENTITY",
        "ASSAULT WITH DEADLY WEAPON, AGGRAVATED ASSAULT",
        'VANDALISM - MISDEAMEANOR ($399 OR UNDER)',
        'BURGLARY FROM VEHICLE']})

    df_test_crime_2 = pd.DataFrame({'Crm Cd Desc': [
        'VANDALISM - FELONY ($400 & OVER, ALL CHURCH VANDALISMS)',
        'ASSAULT WITH DEADLY WEAPON, AGGRAVATED ASSAULT',
        'FIREARMS RESTRAINING ORDER (FIREARMS RO)']})

    test_categorize_crime(df_test_crime, df_test_crime_2)

    test_sector = pd.DataFrame({
            "Description": [
                "Finance and Insurance",
                "Educational Services",
                "Arts, Entertainment, and Recreation"
            ]
        })

    test_clean_sector(test_sector)

    test_business = pd.DataFrame({
        "NAICS": [541600, 454390, 990000],
        "LOCATION": [
            "(34.0223, -118.398)",
            "(34.1954, -118.519)",
            "(34.1017, -118.3092)"
        ],
        "LOCATION START DATE": ["1/1/2020", "1/1/2020", "2/1/2020"]
    })

    naics_test = pd.DataFrame({
        "Sector": ["54", "45"],
        "Short_Desc": ["Scientific Services", "Retail Trade"]
    })

    test_clean_business(test_business, naics_test)

    test_crime = pd.DataFrame({
        "LAT": [34.2124, 34.1993, 34.1847],
        "LON": [-118.4092, -118.4203, -118.4509],
        "DATE OCC": ["11/07/2020", "10/18/2020", "10/30/2020"],
        "TIME OCC": [845, 1845, 1240],
        "Crm Cd Desc": ["THEFT OF IDENTITY",
                        "ASSAULT WITH DEADLY WEAPON, AGGRAVATED ASSAULT",
                        "THEFT OF IDENTITY"]
        })

    test_clean_crime(test_crime)

    business_subset = pd.DataFrame({
        'LAT_round': [34.0010, 34.0100],
        'LON_round': [-118.4010, -118.4100]
    })

    crime_gdf = pd.DataFrame({
        'LAT': [34.0012, 34.0105, 34.0500],
        'LON': [-118.4011, -118.4095, -118.4500],
        'hour': [8, 14, 20]
    })

    test_get_crime_hours_near_business_subse(business_subset, crime_gdf)


if __name__ == '__main__':
    main()
