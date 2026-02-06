import pandas as pd
from datetime import datetime
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
import os
from dotenv import load_dotenv

load_dotenv()



def extract_data():
    df_csv = pd.read_csv("source_data.csv")
    df_excel = pd.read_excel("source_data.xlsx")
    return df_csv, df_excel


def transform_data(df):

    gender_map = {
        "male": "M",
        "m": "M",
        "female": "F",
        "f": "F"
    }

    df["GENDER"] = (
        df["GENDER"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(gender_map)
        .fillna("O")
    )

    df["DOB"] = pd.to_datetime(df["DOB"], errors="coerce").dt.date


    if "ACCOUNT_CREATED" in df.columns:
        df["ACCOUNT_CREATED"] = pd.to_datetime(
            df["ACCOUNT_CREATED"], errors="coerce"
        )

    df["LOAD_TIMESTAMP"] = datetime.now()

    return df


def create_raw_layer(df_csv, df_excel):
    df_raw = pd.concat([df_csv, df_excel], ignore_index=True)
    return df_raw


def create_final_layer(df_csv, df_excel):

    df_joined = pd.merge(
        df_csv,
        df_excel,
        on="USER_ID",
        how="inner",
        suffixes=("_CSV", "_XLSX")
    )

    df_joined["FULL_NAME"] = df_joined["FULL_NAME_CSV"]
    df_joined["GENDER"] = df_joined["GENDER_CSV"]
    df_joined["DOB"] = pd.to_datetime(
    df_joined["DOB_CSV"], errors="coerce"
    ).dt.date



    # Calculate Age
    df_joined["DOB"] = pd.to_datetime(
    df_joined["DOB_CSV"], errors="coerce"
    )

    today = pd.Timestamp.today()

    df_joined["AGE"] = (
    (today - df_joined["DOB"]).dt.days // 365
    )


    # Filter Age > 18
    df_filtered = df_joined[df_joined["AGE"] > 18]

    # Select only clean columns
    df_final = df_filtered[[
        "USER_ID",
        "FULL_NAME",
        "GENDER",
        "DOB",
        "AGE"
    ]]

    return df_final


def get_connection():
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA")
    )
    return conn



# def load_data(conn, df_raw, df_final):

#     # Reset index (VERY IMPORTANT)
#     df_raw = df_raw.reset_index(drop=True)
#     df_final = df_final.reset_index(drop=True)

#     # Ensure uppercase column names
#     df_raw.columns = df_raw.columns.str.upper()
#     df_final.columns = df_final.columns.str.upper()

#     # Load RAW table
#     write_pandas(conn, df_raw, "RAW_USER_DATA")

#     # Load FINAL table
#     write_pandas(conn, df_final, "FINAL_USER_DATA")

#     print("RAW rows:", len(df_raw))
#     print("FINAL rows:", len(df_final))

#     cursor = conn.cursor()
#     cursor.execute("SELECT CURRENT_DATABASE(), CURRENT_SCHEMA(), CURRENT_ROLE()")
#     print(cursor.fetchone())
#     cursor.close()

def load_data(conn, df_raw, df_final):

    df_raw = df_raw.reset_index(drop=True)
    df_final = df_final.reset_index(drop=True)

    # Convert DOB to pure date for Snowflake
    df_raw["DOB"] = pd.to_datetime(df_raw["DOB"]).dt.date
    df_final["DOB"] = pd.to_datetime(df_final["DOB"]).dt.date

    df_raw.columns = df_raw.columns.str.upper()
    df_final.columns = df_final.columns.str.upper()

    write_pandas(conn, df_raw, "RAW_USER_DATA")
    write_pandas(conn, df_final, "FINAL_USER_DATA")




def main():

    # Extract
    df_csv, df_excel = extract_data()

    # Transform both sources BEFORE join
    df_csv = transform_data(df_csv)
    df_excel = transform_data(df_excel)

    # Raw Layer
    df_raw = create_raw_layer(df_csv, df_excel)

    # Final Layer
    df_final = create_final_layer(df_csv, df_excel)

    # Connect
    conn = get_connection()

    # Load
    load_data(conn, df_raw, df_final)

    conn.close()


if __name__ == "__main__":
    main()

