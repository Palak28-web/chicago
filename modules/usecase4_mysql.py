import mysql.connector
from config import DB_CONFIG
import os
import pandas as pd
from flask import current_app
import matplotlib.pyplot as plt
import seaborn as sns

def get_mysql_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"]
    )

# --------------------------------------------
# --------------------------------------------

def insert_crime_data(df):
    conn = get_mysql_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT IGNORE INTO chicago_crime_datasets (
        id, case_number, crime_date, block, iucr_code, location_desc, arrest, domestic,
        beat_num, district_code, ward_no, community_code, fbi_code,
        x_coordinate, y_coordinate, year, date_of_update,
        latitude, longitude, location, dayOfWeek, month
    ) VALUES (
        %s, %s, %s, %s, %s, %s,%s, %s,
        %s, %s, %s, %s, %s,
        %s, %s, %s, %s,
        %s, %s, %s,%s, %s
    )
    """

    data = []
    for _, row in df.iterrows():
        data.append((
            row['id'],
            row['case_number'],
            row['date'],
            row['block'],
            row['iucr_code'],
            row['location_desc'],
            bool(row['arrest']),
            bool(row['domestic']),
            row['beat_num'],
            row['district_code'],
            row['ward_no'],
            row['community_code'],
            row['fbi_code'],
            row['x_coordinate'],
            row['y_coordinate'],
            row['year'],
            row['date_of_update'],
            row['latitude'],
            row['longitude'],
            row['location'],
            row['month'],
            row['dayOfWeek'],
        ))

    cursor.executemany(insert_query, data)
    # print(data['year'])
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)


# -----------------------------------------
# ----------------------------------------------

def insert_city_community_data(df):
    df = df.astype(object)
    conn = get_mysql_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT IGNORE INTO chicago_city_community (
        community_code, community_name, population, area_sqmile, area_sqkm, density_per_sqmi, density_per_sqkm
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s
    )
    """

    data = []
    for _, row in df.iterrows():
        data.append((
            row['community_code'],
            row['community_name'],
            row['population'],
            row['area_sqmile'],
            row['area_sqkm'],
            row['density_per_sqmi'],
            row['density_per_sqkm']
        ))

    cursor.executemany(insert_query, data)
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)

def read_csv_community():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "chicago_city_community.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    # print(df.isnull().sum())

    # print(df.head(10).to_html)

    return df

# -----------------------------------------------
# -----------------------------------------------

def insert_district_ps_info(df):
    conn = get_mysql_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT IGNORE INTO chicago_district_ps_info (
        district_code, district_name, city, state, zip, website, phone, fax, tty, x_coordinate,y_coordinate, latitude, longitude, location
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """

    data = []
    for _, row in df.iterrows():
        data.append((
            row['DISTRICT_CODE'],
            row['DISTRICT_NAME'],
            row['CITY'],
            row['STATE'],
            row['ZIP'],
            row['WEBSITE'],
            row['PHONE'],
            row['FAX'],
            row['TTY'],
            row['X_COORDINATE'],
            row['Y_COORDINATE'],
            row['LATITUDE'],
            row['LONGITUDE'],
            row['LOCATION']
        ))

    cursor.executemany(insert_query, data)
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)

def read_csv_district():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "chicago_district_ps_info.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    # print(df.isnull().sum())

    # print(df.head(10).to_html)

    return df

# -----------------------------------------------
# -----------------------------------------------

def insert_police_beat_info(df):
    df = df.astype(object)

    conn = get_mysql_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT IGNORE INTO chicago_police_beat_info (
        district, sector, beat, beat_num
    ) VALUES (
        %s, %s, %s, %s
    )
    """

    data = []
    for _, row in df.iterrows():
        data.append((
            row['DISTRICT'],
            row['SECTOR'],
            row['BEAT'],
            row['BEAT_NUM']
        ))

    cursor.executemany(insert_query, data)
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)

def read_csv_police_beat():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "chicago_police_beat_info.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    # print(df.isnull().sum())

    # print(df.head(10).to_html)

    return df

# -----------------------------------------------
# -----------------------------------------------

def insert_ward_offices(df):
    df = df.astype(object)

    conn = get_mysql_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT IGNORE INTO chicago_ward_offices (
        ward, alderman, address, city, state, zipcode, ward_phone, ward_fax, email, website, location_zip, location_city, location, location_address, location_state, city_hall_address, city_hall_city, city_hall_state, city_hall_zipcode, city_hall_phone
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """

    data = []
    for _, row in df.iterrows():
        data.append((
            row['ward'],
            row['alderman'],
            row['address'],
            row['city'],
            row['state'],
            row['zipcode'],
            row['ward_phone'],
            row['ward_fax'],
            row['email'],
            row['website'],
            row['location_zip'],
            row['location_city'],
            row['location'],
            row['location_address'],
            row['location_state'],
            row['city_hall_address'],
            row['city_hall_city'],
            row['city_hall_state'],
            row['city_hall_zipcode'],
            row['city_hall_phone'],
        ))

    cursor.executemany(insert_query, data)
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)

def read_csv_ward_offices():
    file_path = os.path.join(
        current_app.root_path,
        "static",
        "data",
        "chicago_ward_offices.csv"
    )
    df = pd.read_csv(
        file_path,
        engine="python",      
        on_bad_lines="skip"
    )

    print(df.isnull().sum())
    # Select only string/object columns
    # string_cols = df.select_dtypes(include=['object', 'string']).columns
    # print(string_cols)

    # # Replace null values only in string columns
    # df[string_cols] = df[string_cols].fillna("Not Available")
    int_cols = ['zipcode', 'city_hall_zipcode']
    print(int_cols)
    df = df.dropna(subset=int_cols)

    df.fillna('Not Available', inplace=True)
    print(df.isnull().sum())

    print(df.head(10).to_html)

    return df
# -----------------------------------------------
# -----------------------------------------------

def insert_iucr_codes(df):
    df = df.astype(object)

    conn = get_mysql_connection()
    cursor = conn.cursor()

    df_unique = (
        df[['IUCR', 'PRIMARY_TYPE ', 'DESCRIPTION', 'INDEX CODE']]
        .drop_duplicates(subset=['IUCR'])
    )

    insert_query = """
    INSERT ignore INTO iucr_codes ( iucr, primary_type, description, index_code
    ) VALUES (
     %s, %s, %s, %s
    )
    """

    data = []
    for _, row in df_unique.iterrows():
        data.append((
            str(row['IUCR']).strip(),          
            row['PRIMARY_TYPE '],
            row['DESCRIPTION'],
            row['INDEX CODE']
        ))

    cursor.executemany(insert_query, data)
    conn.commit()

    cursor.close()
    conn.close()

    return len(data)

def read_csv_iucr_codes():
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

    print(df.isnull().sum())
   
    

    df.fillna('Not Available', inplace=True)
    print(df.isnull().sum())

    print(df.head(10).to_html)

    return df


# ------------------------------------------------------
# ------------------------------------------------------

def insert_vw_crime_yearly_to_pd():
    conn = get_mysql_connection()   

    df_yearly = pd.read_sql("SELECT * FROM vw_crime_yearly", conn)
    print(df_yearly)
    
    conn.commit()
    conn.close()

    return df_yearly



# ------------------------------------------------------
# ------------------------------------------------------

def insert_vw_crime_by_category_to_pd():
    conn = get_mysql_connection()   

    df_category = pd.read_sql("SELECT * FROM vw_crime_by_category", conn)
    print(df_category)
    
    conn.commit()
    conn.close()

    return df_category


# ------------------------------------------------------
# ------------------------------------------------------

def plot_yearly_crimes():
    df_yearly = insert_vw_crime_yearly_to_pd()
    image_folder = os.path.join("static", "images")


    # Yearly Crimes Plot
    plt.figure(figsize=(10,6))
    sns.barplot(x='year', y='total_crimes', data=df_yearly, palette='Blues_d')
    plt.title('Total Crimes Per Year', fontsize=16)
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Total Crimes', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()

    # Save image
    yearly_image_path = os.path.join(image_folder, "yearly_crimes.png")
    plt.savefig(yearly_image_path)
    plt.close()  # Close the plot to free memory


# ------------------------------------------------------
# ------------------------------------------------------

def plot_top_crime_categories():
    df_category = insert_vw_crime_by_category_to_pd()
    top_categories = df_category.sort_values('total_crimes', ascending=False).head(10)

    plt.figure(figsize=(12,6))
    sns.barplot(x='total_crimes', y='crime_category', data=top_categories, palette='Reds_r')
    plt.title('Top 10 Crime Categories', fontsize=16)
    plt.xlabel('Number of Crimes', fontsize=12)
    plt.ylabel('Crime Category', fontsize=12)
    plt.tight_layout()

    image_folder = os.path.join("static", "images")

    # Save image
    category_image_path = os.path.join(image_folder, "top_crime_categories.png")
    plt.savefig(category_image_path)
    plt.close()


# ------------------------------------------------------
# ------------------------------------------------------

def read_unique_crimes():
    conn = get_mysql_connection()

    query = """
    SELECT 
    COUNT(DISTINCT ic.primary_type) AS total_unique_crimes
FROM chicago_crime_datasets cd
JOIN iucr_codes ic
    ON ic.iucr = cd.iucr_code;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return int(df.iloc[0, 0])

# ------------------------------------------------------
# ------------------------------------------------------

def read_arrest_per_year():
    conn = get_mysql_connection()

    query = """
    SELECT
    year,
    COUNT(*) AS total_crimes,
    SUM(arrest) AS total_arrests,
    ROUND(SUM(arrest) * 100.0 / COUNT(*), 2) AS arrest_rate_percent
FROM chicago_crime_datasets
WHERE year IS NOT NULL
GROUP BY year
ORDER BY year;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df

# ------------------------------------------------------
# ------------------------------------------------------

def crimes_per_community():
    conn = get_mysql_connection()

    query = """
    SELECT
    community_code,
    COUNT(*) AS total_crimes
FROM chicago_crime_datasets
WHERE community_code IS NOT NULL
GROUP BY community_code
ORDER BY total_crimes DESC;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    return df
