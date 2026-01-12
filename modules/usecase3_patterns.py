import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from flask import current_app
from modules.usecase4_mysql import get_mysql_connection
import numpy as np

def plot_community_crime_outliers(df):
    community_crime_counts = (
        df.groupby("community_code")
          .size()
          .reset_index(name="total_crimes")
    )

    image_path = os.path.join(
        current_app.root_path,
        "static",
        "images",
        "community_crime_boxplot.png"
    )

    plt.figure(figsize=(10, 5))
    plt.boxplot(
        community_crime_counts["total_crimes"],
        vert=False
    )
    plt.xlabel("Total Crimes per Community")
    plt.title("Box Plot of Crime Counts per Community")
    plt.tight_layout()
    plt.savefig(image_path)
    plt.close()

    return community_crime_counts

def insert_joined_table_crime_community():
    conn = get_mysql_connection()

    query = """
        SELECT
            ca.community_name,
            cd.*
        FROM chicago_crime_datasets cd
        JOIN chicago_city_community ca
            ON cd.community_code = ca.community_code
        WHERE cd.community_code IS NOT NULL;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df


def identify_crime_outliers_iqr():
    """
    Returns communities whose total crime count is an outlier based on IQR.
    """
    # Step 1: fetch full community + crime counts
    conn = get_mysql_connection()
    query = """
        SELECT
            cd.community_code,
            cc.community_name,
            COUNT(*) AS total_crimes
        FROM chicago_crime_datasets cd
        JOIN chicago_city_community cc
            ON cd.community_code = cc.community_code
        GROUP BY cd.community_code, cc.community_name
    """
    df = pd.read_sql(query, conn)
    conn.close()

    # Step 2: Calculate IQR
    Q1 = df["total_crimes"].quantile(0.25)
    Q3 = df["total_crimes"].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound =  Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    # Step 3: Select outliers
    outliers = df[df["total_crimes"] > upper_bound].sort_values(by="total_crimes", ascending=False)

    return outliers, upper_bound, lower_bound


def mean_crimes_per_community(df):
    """
    Calculates mean number of crimes per community per year
    and includes community name
    """

    required_cols = {'community_code', 'community_name', 'year'}
    if not required_cols.issubset(df.columns):
        raise ValueError(
            "DataFrame must contain 'community_code', 'community_name', and 'year'"
        )

    # 1️⃣ Count crimes per community per year
    crimes_per_year = (
        df.groupby(['community_code', 'community_name', 'year'])
          .size()
          .reset_index(name='crimes_per_year')
    )

    # 2️⃣ Calculate mean crimes per community

    mean_crimes = (
        crimes_per_year
        .groupby(['community_code', 'community_name'])['crimes_per_year']
        .agg(np.mean)   # NumPy mean
        .reset_index(name='mean_crimes_per_year')
        .sort_values(by='mean_crimes_per_year', ascending=False)
    )

    return mean_crimes


def plot_numeric_correlation_heatmap(df):
    # Select numeric columns only
    numeric_df = df[[
        'year', 'month', 'arrest', 'domestic',
        'beat_num', 'district_code', 'ward_no',
        'community_code', 'x_coordinate', 'y_coordinate',
        'latitude', 'longitude'
    ]]

    # Correlation matrix
    corr_matrix = numeric_df.corr()

    # Save path
    image_path = os.path.join(
        current_app.root_path,
        "static",
        "images",
        "numeric_feature_correlation_heatmap.png"
    )

    # Plot heatmap
    plt.figure(figsize=(12, 8))
    sns.heatmap(
        corr_matrix,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5
    )

    plt.title("Correlation Matrix of Numeric Crime Features")
    plt.tight_layout()
    plt.savefig(image_path)
    plt.close()

    return corr_matrix