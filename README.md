# Multi-Source ETL Pipeline (CSV & Excel to Snowflake)

## Project Overview

This project implements a Python-based ETL (Extract, Transform, Load)
pipeline that:

-   Extracts user data from two different sources (CSV and Excel)
-   Cleans and standardizes the data (Raw Layer)
-   Applies business logic and filtering (Final Layer)
-   Loads both layers into Snowflake using high-performance bulk loading
    (write_pandas)

The solution follows a layered data engineering approach similar to
modern data warehouse architectures.

------------------------------------------------------------------------

## Architecture

Source Files\
→ Extraction (Pandas)\
→ Raw Layer (Cleansed Data)\
→ Final Layer (Join + Business Rules)\
→ Snowflake (RAW_USER_DATA & FINAL_USER_DATA)

------------------------------------------------------------------------

## Tech Stack

-   Python 3.x
-   Pandas
-   Snowflake
-   snowflake-connector-python (with pandas support)
-   python-dotenv

------------------------------------------------------------------------

## Project Structure

multi_source_etl/ │ ├── etl_pipeline.py ├── source_data.csv ├──
source_data.xlsx ├── requirements.txt ├── .env └── README.md

------------------------------------------------------------------------

## Setup Instructions

### 1. Create Virtual Environment (Optional but Recommended)

python -m venv venv\
venv`\Scripts`{=tex}`\activate`{=tex}

### 2. Install Dependencies

pip install -r requirements.txt

If Snowflake gives pandas-related errors:

pip install "snowflake-connector-python\[pandas\]"

------------------------------------------------------------------------

## Environment Configuration

Create a `.env` file in the root directory:

SNOWFLAKE_USER=your_username\
SNOWFLAKE_PASSWORD=your_password\
SNOWFLAKE_ACCOUNT=your_account_identifier\
SNOWFLAKE_WAREHOUSE=your_warehouse\
SNOWFLAKE_DATABASE=your_database\
SNOWFLAKE_SCHEMA=your_schema

------------------------------------------------------------------------

## Snowflake Table Creation

### RAW Layer Table

CREATE OR REPLACE TABLE RAW_USER_DATA ( USER_ID STRING, FULL_NAME
STRING, GENDER STRING, DOB DATE, EMAIL STRING, COUNTRY STRING,
ACCOUNT_CREATED TIMESTAMP, SOURCE_SYSTEM STRING, LOAD_TIMESTAMP
TIMESTAMP );

### FINAL Layer Table

CREATE OR REPLACE TABLE FINAL_USER_DATA ( USER_ID STRING, FULL_NAME
STRING, GENDER STRING, DOB DATE, AGE INTEGER );

------------------------------------------------------------------------

## Run the Pipeline

python etl_pipeline.py

------------------------------------------------------------------------

## Data Transformations (Raw Layer)

-   Standardizes gender values (M / F / O)
-   Converts DOB to proper date format
-   Converts ACCOUNT_CREATED to timestamp
-   Adds LOAD_TIMESTAMP for auditing

------------------------------------------------------------------------

## Business Logic (Final Layer)

-   Inner Join on USER_ID (records present in both files)
-   Calculates Age from DOB
-   Filters users older than 18
-   Outputs clean business-ready dataset

------------------------------------------------------------------------

## Performance Considerations

-   Uses write_pandas() for bulk loading
-   Avoids row-by-row inserts
-   Uses vectorized Pandas operations (no row loops)

------------------------------------------------------------------------

## Validation Queries

SELECT COUNT(*) FROM RAW_USER_DATA;\
SELECT COUNT(*) FROM FINAL_USER_DATA;

------------------------------------------------------------------------

## Author

Subham Ghosh\
Data Engineering Project
