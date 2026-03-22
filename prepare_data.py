import pandas as pd
import numpy as np


def find_col(df, candidates):
    for col in candidates:
        if col in df.columns:
            return col
    return None


def main():
    input_path = "data/emdat_raw.csv"
    output_path = "data/disasters.csv"

    df = pd.read_csv(input_path)

    year_col = find_col(df, ["Year", "Start Year", "year"])
    month_col = find_col(df, ["Start Month", "Month", "month"])
    country_col = find_col(df, ["Country", "country"])
    continent_col = find_col(df, ["Continent", "continent"])
    dtype_col = find_col(df, ["Disaster Type", "disaster_type"])
    subtype_col = find_col(df, ["Disaster Subtype", "disaster_subtype"])
    deaths_col = find_col(df, ["Total Deaths", "deaths"])
    affected_col = find_col(df, ["Total Affected", "affected_population"])
    damage_col = find_col(df, ["Total Damages ('000 US$)", "Total Damages, Adjusted ('000 US$)", "damage"])
    latitude_col = find_col(df, ["Latitude", "latitude"])
    longitude_col = find_col(df, ["Longitude", "longitude"])

    required = {
        "year": year_col,
        "country": country_col,
        "continent": continent_col,
        "disaster_type": dtype_col,
    }

    missing = [k for k, v in required.items() if v is None]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    cleaned = pd.DataFrame({
        "year": pd.to_numeric(df[year_col], errors="coerce"),
        "month": pd.to_numeric(df[month_col], errors="coerce") if month_col else np.nan,
        "country": df[country_col].astype(str).str.strip(),
        "continent": df[continent_col].astype(str).str.strip(),
        "disaster_type": df[dtype_col].astype(str).str.strip(),
        "disaster_subtype": df[subtype_col].astype(str).str.strip() if subtype_col else "Unknown",
        "deaths": pd.to_numeric(df[deaths_col], errors="coerce") if deaths_col else 0,
        "affected_population": pd.to_numeric(df[affected_col], errors="coerce") if affected_col else 0,
        "damage": pd.to_numeric(df[damage_col], errors="coerce") if damage_col else 0,
        "latitude": pd.to_numeric(df[latitude_col], errors="coerce") if latitude_col else np.nan,
        "longitude": pd.to_numeric(df[longitude_col], errors="coerce") if longitude_col else np.nan,
    })

    cleaned["year"] = cleaned["year"].fillna(0).astype(int)
    cleaned = cleaned[(cleaned["year"] >= 1970) & (cleaned["year"] <= 2021)]

    cleaned["month"] = cleaned["month"].fillna(0).astype(int)
    cleaned.loc[~cleaned["month"].between(1, 12), "month"] = 0

    for col in ["deaths", "affected_population", "damage"]:
        cleaned[col] = cleaned[col].fillna(0)

    for col in ["country", "continent", "disaster_type", "disaster_subtype"]:
        cleaned[col] = cleaned[col].replace({"nan": "Unknown", "": "Unknown"}).fillna("Unknown")

    cleaned = cleaned.dropna(subset=["year"]).reset_index(drop=True)
    cleaned.to_csv(output_path, index=False)

    print("Cleaned dataset saved to:", output_path)
    print("Rows:", len(cleaned))
    print("Columns:", cleaned.columns.tolist())


if __name__ == "__main__":
    main()