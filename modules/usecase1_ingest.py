# ---------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------
# importing the important modules, packages and functions
import os
import pandas as pd
from flask import current_app
import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------
#  reading and cleaning the chicago_crime_dataset.csv file
def read_csv():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "chicago_crime_dataset.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    row_number, column_number = df.shape

    # ----------------converting the date column in the dataframe to type datetime
    date_column = "date" 
    if date_column in df.columns:
        df[date_column] = pd.to_datetime(df[date_column], format="%m/%d/%Y", errors="coerce")

    if 'date_of_update' in df.columns:
        df['date_of_update'] = pd.to_datetime(df['date_of_update'], format="%m/%d/%Y", errors="coerce")

    # ------------------replacing the null values with mean and NA string
    df.drop("Unnamed: 20", axis=1 , inplace = True)
    # print(df.isnull().sum())
    # percentage of null values per column
    missing_percentage = np.isnan(df
                                  .select_dtypes(include=[np.number])
                                  ).sum(axis=0) / len(df) * 100
    print(missing_percentage)
    # ---------------------if there are 50% of the null values in any column then it not a good practice to drop those rows as it will result in losing more than half of the data which is not a good practice. we can either replace it with mean, mode or median or may be zero as well.
    print(df.isnull().sum())
    df.dropna(inplace=True)
    # print(df.isnull().sum())

    # -------------------converting all the strings to uppercase and stripping al the leading and trailing whitespaces.
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].str.upper().str.strip()

    # ------------------adding the year, month and dayofweek column
    # df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['dayOfWeek'] = df['date'].dt.day_name()
    
    # -----------------dropping the unnecessary unammed column

    # --------------calculting the number of crimes per year
    crimes_per_year = df.groupby('year').size().reset_index(name='total_crimes')
    # print(crimes_per_year)

    # -------------plotting a bar graph of year vs crime
    plt.figure(figsize=(10,5))
    plt.bar(crimes_per_year['year'], crimes_per_year['total_crimes'], color='skyblue')
    plt.xlabel('Year')
    plt.ylabel('Total Crimes')
    plt.title('Total Crimes Per Year')
    plt.xticks(rotation=45)

    plot_path = os.path.join(current_app.root_path, "static", "images", "crimes_per_year.png")
    os.makedirs(os.path.dirname(plot_path), exist_ok=True)
    plt.savefig(plot_path)
    plt.close()

    return df, row_number, column_number

# ---------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------
# calculating the numbeer of crimes per year and their percentage
def crimes_per_yr():
    df, row_number, col_number = read_csv()
    number_of_rows, number_of_columns = df.shape
    crimes_per_year = df.groupby('year').size().reset_index(name='total_crimes')
    crimes_per_year['crime_percentage'] = (
        crimes_per_year['total_crimes'] * 100 / number_of_rows
    ).round(2)
    print(crimes_per_year)
    return crimes_per_year

# ---------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------
# detecting the outliers
def outliers():
    df, row_number, col_number=read_csv()
    
    date_numeric = df['date'].astype('int64') // 10**9
    Q1 = date_numeric.quantile(0.25)
    Q3 = date_numeric.quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    date_outliers = df[
        (df['date'].astype('int64') // 10**9 < lower_bound) |
        (df['date'].astype('int64') // 10**9 > upper_bound)
    ]

    # print(upper_bound)
    # print(df['date'].astype('int64'))

    print("Number of date outliers:", len(date_outliers))
    print(date_outliers[['date']].head())

    return date_outliers