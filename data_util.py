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

        # CLEAN COLUMN NAMES
        df.columns = df.columns.astype(str).str.strip()

        # STANDARDISE COLUMN NAMES
        df = df.rename(
            columns=COLUMN_MAPPINGS.get(school_name, {})
        )

        df.columns = df.columns.astype(str).str.strip()

        # TRACK ORIGINAL EXCEL FILE AND ROW
        df["_source_file"] = file_path.name
        df["_source_row"] = range(2, len(df) + 2)

        # STANDARDISE CHECK-UP DATE
        if "checkup_date" in df.columns:

            df["checkup_date"] = pd.to_datetime(
                df["checkup_date"].replace(
                    ["Not Available", "Not Mentioned"], pd.NA
                ),
                dayfirst=True,
                errors="coerce"
            )

        # STANDARDISE CHECK YEAR
        if "check_year" in df.columns:

            existing_year = pd.to_numeric(
                df["check_year"],
                errors="coerce"
            )

        else:
            existing_year = pd.Series(
                pd.NA,
                index=df.index,
                dtype="Int64"
            )

        # RECOVER MISSING YEARS FROM CHECK-UP DATE
        if "checkup_date" in df.columns:

            date_year = df["checkup_date"].dt.year

            existing_year = existing_year.fillna(date_year)

        df["check_year"] = existing_year.astype("Int64")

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

    if hasattr(value, "as_py"):
        value = value.as_py()

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def save_edited_data(original_df, edited_rows):

    updated_count = 0
    saved_files = set()
    modified_files = set()
    skipped_columns = set()
    skipped_rows = 0
    workbooks = {}

    internal_columns = {
        "_source_file",
        "_source_row",
        "school"
    }

    try:

        # Editor row keys are display positions; editor_df is reset to match.
        for row_position, changes in edited_rows.items():

            try:
                row_position = int(row_position)
            except (TypeError, ValueError):
                skipped_rows += 1
                continue

            if not isinstance(changes, dict) or not changes:
                continue

            if row_position < 0 or row_position >= len(original_df):
                skipped_rows += 1
                continue

            row = original_df.iloc[row_position]
            source_file = row["_source_file"]
            source_row = row["_source_row"]

            if pd.isna(source_file) or pd.isna(source_row):
                raise ValueError(
                    f"Missing Excel source tracking for edited row "
                    f"{row_position + 1}."
                )

            source_file = str(source_file)
            source_row = int(source_row)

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
                    str(cell.value).strip(): cell.column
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

            # WRITE CHANGED CELLS
            for column, new_value in changes.items():

                if column in internal_columns:
                    skipped_columns.add(column)
                    continue

                if column not in original_df.columns:
                    skipped_columns.add(column)
                    continue

                excel_column = reverse_mapping.get(
                    column, column
                )

                if excel_column not in headers:
                    skipped_columns.add(column)
                    continue

                value = convert_to_excel_value(new_value)
                if (
                    value is not None
                    and isinstance(original_df[column].dtype, pd.StringDtype)
                ):
                    value = str(value)

                cell = worksheet.cell(
                    row=source_row,
                    column=headers[excel_column]
                )
                cell.value = value
                if column == "check_year":
                    cell.number_format = "0"

                updated_count += 1
                modified_files.add(source_file)

        # SAVE MODIFIED WORKBOOKS ONLY
        for source_file, data in workbooks.items():

            workbook = data["workbook"]

            if source_file in modified_files:
                workbook.save(DATA_FOLDER / source_file)
                saved_files.add(source_file)

            workbook.close()

    except Exception:

        for data in workbooks.values():

            try:
                data["workbook"].close()
            except Exception:
                pass

        raise

    # CLEAR CACHED DATA
    if updated_count > 0:
        load_data.clear()

    return updated_count, saved_files, skipped_columns, skipped_rows