# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# importing the important modules, packages and files
import os
import pandas as pd
from flask import current_app
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from modules.usecase4_mysql import get_mysql_connection

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# reading the iucr_codes.csv.csv file
def read_csv2():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "iucr_codes.csv.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    return df

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# inserting the joined table chicago_crime_datasets and iucr_codes
def insert_joined_table_crime_iucr():
    conn = get_mysql_connection()

    query = """
        SELECT
            ic.primary_type AS crime_type,
            COUNT(*) AS total_crimes,
            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM chicago_crime_datasets),
                2
            ) AS crime_percentage
        FROM chicago_crime_datasets c
        JOIN iucr_codes ic
            ON ic.iucr = c.iucr_code
        GROUP BY ic.primary_type
        ORDER BY total_crimes DESC
        LIMIT 10;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# plotting the top 10 crimes
def plot_top_10_crimes():
    df = insert_joined_table_crime_iucr()

    image_path = os.path.join(
        current_app.root_path,
        'static',
        'images',
        'top_10_crime_types.png'
    )

    plt.figure(figsize=(10, 6))
    plt.bar(df['crime_type'], df['total_crimes'])
    plt.xlabel('Crime Type')
    plt.ylabel('Number of Crimes')
    plt.title('Top 10 Crime Types (Actual Incidents)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    plt.savefig(image_path)
    plt.close()

    return df

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# return the table crimes per year
def crime_per_yr():
    df = read_csv2()
    crimes_per_year = df.groupby('PRIMARY_TYPE ').size().reset_index(name='total_crimes').sort_values(by='total_crimes', ascending=False).head(10)
    print(crimes_per_year['total_crimes'])
    return crimes_per_year

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# reading the top 10 communities with highest crimes
def read_top_communities_with_crimes():
    conn = get_mysql_connection()

    query = """
        SELECT
            cc.community_code,
            cc.community_name,
            COUNT(*) AS total_crimes
        FROM chicago_crime_datasets cd
        JOIN chicago_city_community cc
            ON cd.community_code = cc.community_code
        GROUP BY cc.community_code, cc.community_name
        ORDER BY total_crimes DESC
        LIMIT 10;
    """

    df = pd.read_sql(query, conn)
    conn.close()
    return df

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# plotting the top communities with highest crimes
def plot_top_community_crimes(df):
    df = read_top_communities_with_crimes()

    image_path = os.path.join(
        current_app.root_path,
        "static",
        "images",
        "top_communities_by_crime.png"
    )

    plt.figure(figsize=(10,6))
    plt.barh(df["community_name"], df["total_crimes"])
    plt.xlabel("Total Crimes")
    plt.ylabel("Community")
    plt.title("Top 10 Communities by Crime")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    plt.savefig(image_path)
    plt.close()

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# ploting the crimes heatmap with month vs day of week
def plot_month_day_heatmap(df):
    # Create pivot table
    pivot_table = pd.pivot_table(
        df,
        values='id',              
        index='dayOfWeek',
        columns='month',
        aggfunc='count',
        fill_value=0
    )

    print(pivot_table)

    # Order days properly
    day_order = [
        'Monday', 'Tuesday', 'Wednesday',
        'Thursday', 'Friday', 'Saturday', 'Sunday'
    ]
    pivot_table = pivot_table.reindex(day_order)

    image_path = os.path.join(
        current_app.root_path,
        'static',
        'images',
        'crime_heatmap_month_day.png'
    )

    plt.figure(figsize=(12, 6))
    sns.heatmap(
        pivot_table,
        cmap='Reds',
        linewidths=0.5,
        annot=True,
        fmt='d'
    )

    plt.title('Crime Frequency Heatmap (Month vs Day of Week)')
    plt.xlabel('Month')
    plt.ylabel('Day of Week')
    plt.tight_layout()

    plt.savefig(image_path)
    plt.close()

    return pivot_table

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# plotting the arrest rate per year graph
def plot_arrest_rate_per_year(df):
    stats = df.groupby('year').agg(
        tc = ('arrest', 'count'),
        ta = ('arrest', 'sum')
    ).reset_index()

    image_path = os.path.join(
        current_app.root_path,
        "static",
        "images",
        "plot_arrest_rate_per_year.png"
    )

    arrest_rate = stats.ta*100/stats.tc

    stats['arrest_rate'] = arrest_rate

    plt.figure(figsize=(10, 6))
    plt.bar(
        stats["year"].astype(str),
        stats["arrest_rate"]
    )

    plt.xlabel("Year")
    plt.ylabel("Total Crimes")
    plt.title("Arrest Rate Per year")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(image_path)
    plt.close()

    return stats