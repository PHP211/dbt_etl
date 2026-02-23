from datetime import datetime, timedelta
import re
import os
import json
import zipfile
import pandas as pd
from exchangelib import Account, Credentials, DELEGATE, ItemId, Message, FileAttachment, Q
from extract import unzip, print_excel_chunk,print_excel_converted,upload_to_db


def detect_and_convert_dictionaries(series: pd.Series) -> pd.Series:
    def try_parse_dict(value):
        if isinstance(value, str):
            value = value.strip()
            if value.startswith("{") and value.endswith("}"):
                try:
                    import ast
                    return ast.literal_eval(value)
                except:
                    return value
        return value

    converted_series = series.map(try_parse_dict)
    if all(isinstance(val, dict) or pd.isnull(val) for val in converted_series):
        return converted_series
    return series
def detect_and_convert_lists(series: pd.Series) -> pd.Series:
    def try_parse_list(value):
        if isinstance(value, str):
            value = value.strip()
            if value.startswith("[") and value.endswith("]"):
                try:
                    import ast
                    return ast.literal_eval(value)
                except:
                    return value
        return value

    converted_series = series.map(try_parse_list)
    if all(isinstance(val, list) or pd.isnull(val) for val in converted_series):
        return converted_series
    return series
def is_boolean_column(series: pd.Series, lazy_detection: bool = False) -> bool:
    if series.empty or series.isna().all():
        return False

    non_null_series = series.dropna()
    unique_values = non_null_series.unique()

    if lazy_detection and len(non_null_series) > 1000:
        sample_size = min(1000, len(non_null_series))
        sample_data = non_null_series.sample(n=sample_size, random_state=42)
        unique_values = sample_data.unique()

    bool_like_values = {'true', 'false', '1', '0', 'yes', 'no'}
    for val in unique_values:
        val_str = str(val).strip().lower()
        if val_str not in bool_like_values:
            return False
    return True

def convert_object_columns(df: pd.DataFrame, lazy_detection: bool = False) -> pd.DataFrame:
    convert_chunk = df.copy()
    object_cols = [col for col, dtype in df.dtypes.items() if str(dtype) == "object"]

    for col in object_cols:
        try:
            column_data = convert_chunk[col]

            dict_converted = detect_and_convert_dictionaries(column_data)
            if column_data.isna().all():
                convert_chunk[col] = pd.Series([None] * len(convert_chunk), index=convert_chunk.index, dtype="object")
                continue
            if not dict_converted.equals(column_data):
                convert_chunk[col] = dict_converted
                continue
            list_converted = detect_and_convert_lists(column_data)
            if not list_converted.equals(column_data):
                convert_chunk[col] = list_converted
                continue
            if is_boolean_column(column_data, lazy_detection):
                convert_chunk[col] = column_data.map(
                    lambda x: True if str(x).strip().lower() in ['true', '1', 'yes'] else
                          False if str(x).strip().lower() in ['false', '0', 'no'] else None
            )
                continue
            convert_chunk[col] = column_data.astype('string')           
        except Exception as e:
            print(f"Warning: Error processing object column {col}: {e}")
            continue
    return convert_chunk

def clean_oracle_columns(df: pd.DataFrame, source_system: str) -> pd.DataFrame:
    if str(source_system).upper() not in ["ORACLE"]:
        return df
    cleanned_df = df.copy()
    temp = []
    for col in cleanned_df.columns:
        temp.append(col.replace("  ", "").strip())
    cleanned_df.columns = temp
    return cleanned_df

def convert_float_columns(
    df: pd.DataFrame,
    for_upload: bool = False,
    lazy_detection: bool = False
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    
    convert_df = df.copy()
    dtype_mapping: Dict[str, Any] = {}

    float_cols = [col for col, dtype in df.dtypes.items() if str(dtype) in ["float64", "float32", "float"]]

    for col in float_cols:
        try: 
            colunm_data = convert_df[col]
            non_null_mask = colunm_data.notna()
        
            if not non_null_mask.any():
                convert_df[col] = pd.Series([None] * len(convert_df), index=convert_df.index, dtype="object")
                dtype_mapping[col] = sa.String(4000)                
                continue
            if lazy_detection and len(colunm_data) > 1000:
                sample_size = min(1000, len(colunm_data))
                sample_data = colunm_data.sample(n=sample_size, random_state=42)
                sample_mask =sample_data.notna()
                is_interger_like = (sample_data.loc[sample_mask].fillna(-1999999998) % 1 == 0).all()
            else:
                is_interger_like = (colunm_data.loc[non_null_mask].fillna(-1999999998) % 1 == 0).all()
            if is_interger_like:
                if for_upload:
                    convert_df[col] = colunm_data.astype('Int64').replace({pd.NA: None})
                else:
                    convert_df[col] = colunm_data.map(
                        lambda x: "{:.0f}".format(x) if not pd.isnull(x) else None
                    )
            else:
                dtype_mapping[col] = sa.Float

        except Exception as e:
            print(f"Error converting column {col}: {e}")
            continue
    return convert_df, dtype_mapping

def drop_unnamed(df: pd.DataFrame) -> pd.DataFrame:
    df2 = df.copy()

    colnames = df2.columns.astype(str)
    unnamed_mask = colnames.str.match(r"^Unnamed:\s*\d+($|_level_\d+$)", na=False)
    df2 = df2.loc[:, ~unnamed_mask]

    return df2

def convert_dtypes(
    df: pd.DataFrame,
    source_system: str = "ORACLE",
    for_upload: bool = False,
    lazy_detection: bool = False,
):

    if df.empty:
        return df.copy(), {}
    
    # Step 1: Clean column names for Oracle
    converted_df = clean_oracle_columns(df, source_system)

    # Step 2: Handle float columns
    converted_df, dtype_mapping = convert_float_columns(
        converted_df, for_upload, lazy_detection
    )

    # Step 3: Handle object columns (strings, mixed types)
    converted_df = convert_object_columns(converted_df, lazy_detection)

    converted_df = drop_unnamed(converted_df)

    return converted_df, dtype_mapping