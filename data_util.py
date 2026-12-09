
import pandas as pd
import streamlit as st


# SCHOOL CONFIGURATION
SCHOOL_CONFIG = [
    {
        "name": "DPS",
        "file": "data/dps-school-final.xlsx",
        "column_mapping": {}
    },
    {
        "name": "DBS",
        "file": "data/dbs_csv.xlsx",
        "column_mapping": {}
    }
]


# COMMON EYESIGHT ID COLUMNS
id_columns = [
    "right_naked_eyesight_id",
    "right_spects_eyesight_id",
    "left_naked_eyesight_id",
    "left_spects_eyesight_id"
]

# SCHOOL-SPECIFIC OPTIONAL COLUMNS
optional_columns = [
    "age",
    "check_year",
    "date_validity",
    "extra_ocular_movement",
    "bmi",
    "bmi_catagory"
]

@st.cache_data(ttl=0)
def load_data():

    datasets = []

    for school in SCHOOL_CONFIG:

        df = pd.read_excel(school["file"])
        # Standardise check-up dates
        if "checkup_date" in df.columns:
            df["checkup_date"] = df["checkup_date"].apply(
                lambda x: pd.to_datetime(x, dayfirst=True, errors="coerce")
                if pd.notna(x) and str(x).strip().lower() not in ["not available", "not mentioned"]
                else pd.NaT
            )
        # Derive check-up year
        df["check_year"] = df["checkup_date"].dt.year.astype("Int64")

        # Standardise column names
        df = df.rename(columns=school["column_mapping"])
        # Ensure optional columns exist for every school
        for col in optional_columns:
            if col not in df.columns:
                df[col] = pd.NA
        # Standardise DOB
        if "dob" in df.columns:
            df["dob"] = df["dob"].apply(
                lambda x: x.strftime("%d-%m-%Y")
                if pd.notna(x) and hasattr(x, "strftime")
                else x
            ).astype("string")

        # Standardise eyesight ID data types
        for col in id_columns:
            if col in df.columns:
                df[col] = df[col].astype("string")

        # Identify school
        df["school"] = school["name"]

        datasets.append(df)

    # Combine all schools
    combined_df = pd.concat(
        datasets,
        ignore_index=True,
        sort=False
    )

    return combined_df