# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# Flask entry point file 

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# Importing the modules, functions and packages required

from auth import auth_bp
from flask import Flask, render_template, redirect, url_for, session,request
from modules.usecase1_ingest import ( read_csv, outliers,
    crimes_per_yr)
from modules.usecase2_analysis import (
    plot_top_10_crimes, 
    plot_month_day_heatmap,
    plot_top_community_crimes,
    plot_arrest_rate_per_year,
    insert_joined_table_crime_iucr,
    read_top_communities_with_crimes
)
from modules.usecase3_patterns import (
    mean_crimes_per_community, 
    plot_community_crime_outliers,
    identify_crime_outliers_iqr,
    plot_numeric_correlation_heatmap,
    insert_joined_table_crime_community
    )
from modules.usecase4_mysql import (
    insert_crime_data,
    read_csv_community,
    insert_city_community_data,
    read_csv_district,
    insert_district_ps_info, 
    read_csv_police_beat,
    insert_police_beat_info,
    read_csv_ward_offices,
    insert_ward_offices,
    read_csv_iucr_codes,
    insert_iucr_codes,
    insert_vw_crime_yearly_to_pd,
    insert_vw_crime_by_category_to_pd,
    plot_top_crime_categories,
    plot_yearly_crimes,
    read_unique_crimes,
    read_arrest_per_year,
    crimes_per_community
    )
# from modules.usecase4_mysql import get_mysql_connection
from functools import wraps


# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# Initializing the flask application
app = Flask(__name__)
# initializing the flask secret key
app.secret_key = "Chicago_secret_key"
# blueprint for authentication files
app.register_blueprint(auth_bp)

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# DECORATOR TO ENSURE THAT THE PAGEST LIKE /INGEST, /ANALYSIS, /PATTERNS, /INSERT AND /DASHBOARD CAN'T BE ACCESSED WITHOUT A VALID USER SESSION.

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/auth")
        return f(*args, **kwargs)
    return decorated

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# HOME ROUTE WHICH WILL BASICALLY RENDER THE AUTHENTICATION PAGE.

@app.route("/")
def home():
    return redirect("/auth")

# -----------------------------------------------------------------------
# -----------------------------------------------------------------------
# menu route to display the menu page
@app.route("/menu")
@login_required
def menu():
    return render_template("menu.html", show_cards=True)

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# usecase 1 route 
@app.route("/ingest")
@login_required
def ingest():
    df, row_number, column_number = read_csv()
    # extracting the schema
    schema = df.columns.tolist()
    print(df['year'])
    # extracting the datatypes
    dtypes = df.dtypes.astype(str).to_dict()

    # checking whether the type of date column is changed to datetime or not
    # print(df['date'].dtype)

    # evaluating the number of rows and columns in the dataframe
    number_of_rows, number_of_columns = df.shape
    
    # extracting only first 10 rows
    data_html = df.to_html(index=False)

    # df2 = read_csv2()
    # unique_crimes = df2['PRIMARY_TYPE '].unique().size
    # df.drop("Unnamed: 20", axis=1 , inplace = True)

    date_outliers = outliers()
    date_outlier_len = len(date_outliers)
    date_outliers_html = date_outliers[['date']].to_html()
    # print(date_outliers)
    
    rows_inserted = insert_crime_data(df)

    return render_template(
        "ingest.html",
        schema=schema,
        dtypes=dtypes,
        data_html=data_html,
        number_of_columns_after=number_of_columns,
        number_of_rows_after=number_of_rows,
        number_of_columns_before=column_number,
        number_of_rows_before=row_number,
        rows_inserted  = rows_inserted,
        date_outliers_html=date_outliers_html,
        show_cards=False,
        date_outlier_len=date_outlier_len
    )

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# use case 2 route
@app.route('/analysis')
@login_required
def analysis():
    df2 = insert_joined_table_crime_iucr()
    plot_top_10_crimes()
    # data_html = df.head(10).to_html(index=False)

    # ---------------number of primary type crimes
    yearly_crimes = crimes_per_yr()
    # print(df)

    # ---------------------calculating the arrest percentage

    df1, row_number, column_number = read_csv()
    percentage_arrest = df1['arrest'].sum()*100/len(df1)
    print(percentage_arrest)
    
    stats = df1.groupby('year').agg(
        tc = ('arrest', 'count'),
        ta = ('arrest', 'sum')
    ).reset_index()

    print(stats)

    arrest_rate = stats.ta*100/stats.tc
    print(arrest_rate)

    stats['arrest_rate'] = arrest_rate

    stats_html = stats.to_html(index=False)

    # community_crimes = df1.groupby("community_code").size().reset_index(name="total_community_crimes").sort_values(by='total_community_crimes', ascending=False).head(10)
    # print(community_crimes)

    # community_html = community_crimes.to_html(index=False)

    df = read_top_communities_with_crimes()
    community_html = df.to_html(
        index=False,
        classes="table table-striped table-bordered"
    )


    # community_crimes, community_html = get_top_communities(df1)

    # top_10_crime = df2.groupby('crime_type').size().reset_index(name='total_crimes').sort_values(by='total_crimes', ascending=False)

    # plot
    plot_top_community_crimes(df1)

    pivot_table = plot_month_day_heatmap(df1)

    plot_arrest_rate_per_year(df1)

    return render_template(
        "analysis.html",
        yearly_crimes=yearly_crimes.to_html(),
        percentage_arrest=percentage_arrest,
        community_html = community_html,
        stats_html=stats_html,
        top_10_crime=df2.head(10).to_html(index=False),
        show_cards=False,
        pivot_table = pivot_table.to_html()
    )

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# usecase 3 route
@app.route('/patterns')
@login_required
def patterns():
    df = insert_joined_table_crime_community()
    df1, row_number, column_number = read_csv()
    mean_community_crimes = mean_crimes_per_community(df)
    mean_community_crimes_html = mean_community_crimes.to_html(index=False)
    # Box plot
    plot_community_crime_outliers(df)

    # IQR outliers
    outliers_df, upper_bound, lower_bound = identify_crime_outliers_iqr()

    outliers_html = outliers_df.to_html(index=False)
    outliers_html = outliers_df.to_html(index=False)

    corr_matrix = plot_numeric_correlation_heatmap(df1)
    corr_html = corr_matrix.to_html()

    return render_template(
        "patterns.html",
        mean_community_crimes_html=mean_community_crimes_html,
        outliers_html=outliers_html,
        upper_bound=upper_bound,
        lower_bound = lower_bound,
        corr_html=corr_html,
        show_cards=False
    )

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# usecase 4 route 
@app.route('/insert')
@login_required
def insert():
    df1 = read_csv_community()  
    rows_inserted1 = insert_city_community_data(df1)

    df2 = read_csv_district()   
    rows_inserted2 = insert_district_ps_info(df2)

    df3 = read_csv_police_beat()   
    rows_inserted3 = insert_police_beat_info(df3)

    df4 = read_csv_ward_offices()
    rows_inserted4 = insert_ward_offices(df4)
    
    df5 = read_csv_iucr_codes()
    rows_inserted5 = insert_iucr_codes(df5)

    df6, row_number, column_number = read_csv()
    rows_inserted6 = insert_crime_data(df6)

    # print(df4.head())
    df_yearly = insert_vw_crime_yearly_to_pd()
    df_category = insert_vw_crime_by_category_to_pd()
    plot_top_crime_categories()
    plot_yearly_crimes()
    arrest_per_year = read_arrest_per_year()

    return render_template(
        "mysql.html",
        rows_inserted1=rows_inserted1,
        rows_inserted2=rows_inserted2,
        rows_inserted3=rows_inserted3,
        rows_inserted4=rows_inserted4,
        rows_inserted5=rows_inserted5,
        rows_inserted6=rows_inserted6,
        df_yearly=df_yearly.to_html(),
        df_category=df_category.head(10).to_html(),
        arrest_per_year = arrest_per_year.to_html(),
        crimes_per_community = crimes_per_community().head(10).to_html()
    )

# -----------------------------------------------------------------------
# -----------------------------------------------------------------------
# dashboard route to display the dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    df1 = read_csv_community()  
    # print(df.columns.tolist())
    rows_inserted1 = insert_city_community_data(df1)

    df2 = read_csv_district()   
    rows_inserted2 = insert_district_ps_info(df2)

    df3 = read_csv_police_beat()   
    rows_inserted3 = insert_police_beat_info(df3)

    df4 = read_csv_ward_offices()
    rows_inserted4 = insert_ward_offices(df4)
    
    df5 = read_csv_iucr_codes()
    rows_inserted5 = insert_iucr_codes(df5)

    df6 , row_number, column_number= read_csv()
    rows_inserted6 = insert_crime_data(df6)

    # df2 = read_csv2()
    # unique_crimes = df2['PRIMARY_TYPE '].unique().size

    df = read_unique_crimes()

    return render_template(
        "dashboard.html",
        rows_inserted1=rows_inserted1,
        rows_inserted2=rows_inserted2,
        rows_inserted3=rows_inserted3,
        rows_inserted4=rows_inserted4,
        rows_inserted5=rows_inserted5,
        rows_inserted6=rows_inserted6,
        show_cards=False,
        unique_crimes = df
    )

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# logout route
@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect("/auth")

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# running the app
if __name__ == "__main__":
    app.run(port=8080)