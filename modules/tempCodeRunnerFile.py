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

    crimes_per_year = df.groupby('PRIMARY_TYPE ').size().reset_index(name='total_crimes').sort_values(by='total_crimes', ascending=False).head(10)
    print("Crimes per year", crimes_per_year)

    image_path = os.path.join(
    current_app.root_path,
        'static',
        'images',
        'top_10_crime_types.png'
    )

    plt.figure(figsize=(10, 6))
    plt.bar(crimes_per_year['PRIMARY_TYPE '], crimes_per_year['total_crimes'])
    plt.xlabel('Crime Type')
    plt.ylabel('Total Crimes')
    plt.title('Top 10 Crime Types')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    plt.savefig(image_path)
    plt.close()

    return df