
import pandas as pd
import streamlit as st
from pathlib import Path
from openpyxl import load_workbook


# DATA FOLDER
DATA_FOLDER = Path(__file__).resolve().parent / "data"


# OPTIONAL SCHOOL-SPECIFIC COLUMN MAPPINGS
COLUMN_MAPPINGS = {
    # "school_name": {
    #     "old_column_name": "standard_column_name"
    # }
}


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
    "extra_ocular_movement",
    "bmi",
    "bmi_catagory"
]


def get_school_name(file_path):

    parts = file_path.stem.replace("-", "_").split("_")

    if parts[0].lower() in ["school", "data"] and len(parts) > 1:
        return parts[1].upper()

    return parts[0].upper()


@st.cache_data(show_spinner=False)
def load_data():

    datasets = []

    # AUTOMATICALLY DETECT EXCEL FILES
    excel_files = sorted(
        file for file in DATA_FOLDER.glob("*.xlsx")
        if not file.name.startswith("~$")
    )

    if not excel_files:
        raise FileNotFoundError(
            "No Excel files found in the data folder."
        )

    for file_path in excel_files:

        school_name = get_school_name(file_path)

        df = pd.read_excel(file_path)

        # STANDARDISE COLUMN NAMES
        df = df.rename(
            columns=COLUMN_MAPPINGS.get(school_name, {})
        )

        # TRACK ORIGINAL EXCEL FILE AND ROW
        df["_source_file"] = file_path.name
        df["_source_row"] = range(2, len(df) + 2)

        # STANDARDISE CHECK-UP DATES
        if "checkup_date" in df.columns:

            df["checkup_date"] = pd.to_datetime(
                df["checkup_date"].replace(
                    ["Not Available", "Not Mentioned"], pd.NA
                ),
                dayfirst=True,
                errors="coerce"
            )

            df["check_year"] = (
                df["checkup_date"].dt.year.astype("Int64")
            )

        # ENSURE OPTIONAL COLUMNS EXIST
        for col in optional_columns:
            if col not in df.columns:
                df[col] = pd.NA

        # STANDARDISE DOB
        if "dob" in df.columns:

            df["dob"] = df["dob"].apply(
                lambda x: x.strftime("%d-%m-%Y")
                if pd.notna(x) and hasattr(x, "strftime")
                else x
            ).astype("string")

        # STANDARDISE EYESIGHT ID DATA TYPES
        for col in id_columns:

            if col in df.columns:
                df[col] = df[col].astype("string")

        # IDENTIFY SCHOOL
        df["school"] = school_name

        datasets.append(df)

    # COMBINE ALL SCHOOL DATASETS
    combined_df = pd.concat(
        datasets,
        ignore_index=True,
        sort=False
    )

    return combined_df


def convert_to_excel_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def save_edited_data(edited_df, edited_rows):

    updated_count = 0
    saved_files = set()
    workbooks = {}

    internal_columns = {
        "_source_file",
        "_source_row",
        "school",
        "check_year"
    }

    try:

        # PROCESS ONLY ROWS EDITED IN STREAMLIT
        for row_position, changes in edited_rows.items():

            row_position = int(row_position)

            if not isinstance(changes, dict):
                continue

            if row_position < 0 or row_position >= len(edited_df):
                continue

            # GET ORIGINAL FILE AND EXCEL ROW
            row = edited_df.iloc[row_position]

            source_file = row["_source_file"]
            source_row = int(row["_source_row"])

            if pd.isna(source_file) or pd.isna(row["_source_row"]):
                continue

            source_file = str(source_file)

            # PREVENT INVALID FILE PATHS
            if Path(source_file).name != source_file:
                raise ValueError(
                    f"Invalid source filename: {source_file}"
                )

            file_path = DATA_FOLDER / source_file

            if not file_path.exists():
                raise FileNotFoundError(file_path)

            # OPEN EACH WORKBOOK ONLY ONCE
            if source_file not in workbooks:

                workbook = load_workbook(file_path)
                worksheet = workbook.active

                headers = {
                    str(cell.value): cell.column
                    for cell in worksheet[1]
                    if cell.value is not None
                }

                school_name = get_school_name(file_path)

                reverse_mapping = {
                    new: old
                    for old, new in COLUMN_MAPPINGS.get(
                        school_name, {}
                    ).items()
                }

                workbooks[source_file] = {
                    "workbook": workbook,
                    "worksheet": worksheet,
                    "headers": headers,
                    "mapping": reverse_mapping
                }

            workbook_data = workbooks[source_file]

            worksheet = workbook_data["worksheet"]
            headers = workbook_data["headers"]
            reverse_mapping = workbook_data["mapping"]

            # WRITE ONLY THE ACTUAL CHANGED VALUES
            for column, new_value in changes.items():

                if column in internal_columns:
                    continue

                if column not in edited_df.columns:
                    continue

                excel_column = reverse_mapping.get(
                    column, column
                )

                # Skip derived or optional columns
                # that do not exist in the source workbook.
                if excel_column not in headers:
                    continue

                value = convert_to_excel_value(new_value)

                worksheet.cell(
                    row=source_row,
                    column=headers[excel_column]
                ).value = value

                updated_count += 1

        # SAVE ONLY WORKBOOKS THAT RECEIVED EDITS
        for source_file, data in workbooks.items():

            workbook = data["workbook"]

            workbook.save(DATA_FOLDER / source_file)
            workbook.close()

            saved_files.add(source_file)

    except Exception:

        for data in workbooks.values():

            try:
                data["workbook"].close()
            except Exception:
                pass

        raise

    # CLEAR CACHED DATA AFTER SUCCESSFUL SAVING
    if updated_count > 0:
        load_data.clear()

    return updated_count, saved_files