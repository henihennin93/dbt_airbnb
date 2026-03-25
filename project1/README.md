# Airbnb Analytics dbt Project

## Overview

This dbt project transforms raw Airbnb datasets into clean, tested, and analytics-ready models.

It works with three main Airbnb data domains:

- **Listings**
- **Hosts**
- **Reviews**

The project starts from raw source data, cleans and standardizes it in the `src` layer, builds curated dimensions in the `dim` layer, and creates fact models in the `fct` layer. It also includes snapshots, tests, analyses, macros, and seed-based enrichment logic.

The main purpose of this project is to provide a reliable, warehouse-ready dataset for downstream analytics and reporting.

---

## Project Structure

```text
models/
├── src/        # Raw source / staging models
├── dim/        # Dimension models
├── fct/        # Fact models
├── mart/       # Business-oriented marts
├── analysis/   # Analytical SQL checks
├── snapshots/  # SCD tracking for source data
├── seeds/      # Static CSV reference data
```

---

## Data Flow

### 1. Source Layer (`src`)

The `src` models load raw Airbnb source data and standardize column names.

Examples include:

- `src_hosts`
- `src_listing`
- `src_reviews` *(one model reference appears as `src_reveiws`, which may be a typo to review)*

These models pull data from raw source tables such as:

- `source('project1', 'hosts')`
- `source('project1', 'listings')`

Typical transformations at this stage include:

- renaming IDs into clearer business fields such as `host_id` and `listing_id`
- exposing timestamps like `created_at` and `updated_at`
- preserving raw pricing values before cleansing

---

### 2. Dimension Layer (`dim`)

The dimension layer cleans and enriches source models.

#### `dim_hosts_cleansed`

This model cleans host data by:

- replacing missing host names with `'Anonymus'`
- keeping host attributes such as:
  - `host_id`
  - `host_name`
  - `is_superhost`
  - `created_at`
  - `updated_at`

#### `dim_listings_cleansing`

This model cleans listing data by:

- replacing `minimum_nights = 0` with `1`
- converting raw string price fields into numeric values
- keeping listing-level attributes such as:
  - `listing_id`
  - `listing_name`
  - `room_type`
  - `minimum_nights`
  - `host_id`
  - `price`
  - `created_at`
  - `updated_at`

#### `dim_listing_w_hosts`

This model combines cleaned listings with cleaned host information into a richer dimensional model.

It includes:

- listing attributes
- host attributes
- host superhost status
- a consolidated `updated_at` using `GREATEST(...)`

This model is especially useful for downstream joins with review facts.

---

### 3. Fact Layer (`fct`)

The main fact model in this project is:

#### `fct_reviews`

This model stores review-level facts and is materialized as an **incremental model**.

Key behaviors:

- filters out rows where `review_text` is null
- generates a surrogate key called `review_id`
- incrementally loads only records where `review_date` is greater than the maximum `review_date` already present in the target table

This makes the fact model more efficient because it only processes newly arrived review records instead of rebuilding the full dataset every time.

---

### 4. Mart Layer

The project also contains a mart model:

#### `mart_fullmoon_review`

This mart enriches review data with a full-moon classification.

It joins the `fct_reviews` model with a seed table called `seed_full_moon_dates` and labels each review as:

- `full moon`
- `not full moon`

Based on the current model logic, a review is classified as **full moon** when its `review_date` is exactly **one day after** a `full_moon_date` from the seed.

---

## Seeds

The project uses a CSV seed:

### `seed_full_moon_dates`

This CSV file is stored in the `seeds` folder and contains reference dates for full moon events.

It is used by the `mart_fullmoon_review` model to enrich review data with a full-moon flag.

**Important logic note:**  
The current mart logic does not classify the exact full moon date itself as `"full moon"`. Instead, it classifies the **next day** after the full moon date as `"full moon"`.

---

## Snapshots

The project includes snapshots for tracking slowly changing raw source data.

### `src_host_snapshot`

Tracks changes in the raw `hosts` source using:

- `unique_key: id`
- `strategy: timestamp`
- `updated_at: updated_at`
- `hard_delete: invalidate`

### `scd_raw_listing`

Tracks changes in the raw `listings` source using:

- `unique_key: id`
- `strategy: timestamp`
- `updated_at: updated_at`
- `hard_delete: invalidate`

These snapshots allow the project to preserve historical changes over time.

---

## Tests

This project includes built-in and custom dbt testing patterns.

### Unit Test

A unit test validates the full moon mart logic.

Sample expectation:

- review date before full moon → `not full moon`
- review date on full moon → `not full moon`
- review date one day after full moon → `full moon`

### Custom Generic Test

The project also includes a custom generic test:

#### `minimum_row_count`

This test ensures that a model contains at least a defined minimum number of rows.

It is useful for detecting broken pipelines, empty loads, or incomplete upstream ingestion.

---

## Analyses

The `analysis` layer contains SQL queries for data quality and business validation.

Examples include checks for:

- listings where `minimum_nights < 1`
- reviews that happened before listing creation dates after joining dimension and fact models

These analyses help validate assumptions and identify anomalies.

---

## Macros

The project contains several custom macros, including:

### Utility and Data Quality Macros

- `positive_values(model, column_name)`  
  Checks for values greater than zero.

- `no_empty_strings(model)`  
  Checks string columns for null or empty values.

### Learning and Logging Macros

- `learn_logging()`
- `learn_variables()`

These appear to be helper macros for learning and debugging Jinja/dbt behavior.

---

## Materializations

This project uses multiple dbt materialization strategies:

- **view**  
  Used for lightweight transformed models such as cleaned dimensions

- **table**  
  Used for stable curated outputs such as marts

- **incremental**  
  Used for `fct_reviews` so only new review records are processed

This layered setup balances performance, cost, and maintainability.

---

## What This Project Delivers

At a high level, this dbt project delivers:

- a cleaned and standardized Airbnb dataset
- curated host and listing dimensions
- an incremental review fact table
- historical source tracking via snapshots
- seed-based enrichment for full moon analysis
- reusable tests and macros for quality assurance
- analytical validation queries for debugging and monitoring

This makes the project useful for:

- listing performance analysis
- host and superhost analysis
- review trend analysis
- event-based and temporal enrichment
- data quality assurance in ELT pipelines

---

## Example dbt Commands

```bash
dbt seed
dbt snapshot
dbt run
dbt test
```

You can also run specific layers:

```bash
dbt run --select src
dbt run --select dim
dbt run --select fct
dbt run --select mart
```

---

## Suggested Improvements

A few items may be worth refining:

1. Standardize naming:
   - `src_reveiws` appears to be misspelled and may need to be renamed to `src_reviews`
   - `Anonymus` may be intended to be `Anonymous`
   - folder naming should consistently use `fact` or `fct`

2. Clarify business logic:
   - the full moon mart currently labels the day **after** the full moon as `"full moon"`
   - if this is intentional, document it clearly
   - if not, adjust the join logic

3. Expand documentation:
   - add more column descriptions in `schema.yml`
   - add source freshness tests
   - add more uniqueness and relationship tests

---

## Conclusion

This dbt project transforms raw Airbnb listings, hosts, and reviews into a structured dimensional model with a performant incremental fact table and additional business logic through marts, seeds, snapshots, tests, and macros.

It provides a solid foundation for trustworthy Airbnb analytics.
