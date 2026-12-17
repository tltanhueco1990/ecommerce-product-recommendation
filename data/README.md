
# Dataset Documentation

## 1. Data Source

- Dataset: Online Retail
- Repository: UCI Machine Learning Repository
- Author: Daqing Chen
- Publication year: 2015
- DOI: https://doi.org/10.24432/C5BW33
- Source: https://archive.ics.uci.edu/dataset/352/online+retail

The dataset contains historical transactions from a UK-based
online retailer. Monetary values are denominated in GBP.

## 2. Dataset Acquisition

1. Visit the official UCI dataset page.
2. Download the Online Retail dataset.
3. Extract the downloaded archive if necessary.
4. Place the original Excel dataset at
   `data/raw/online retail.xlsx`.

Raw datasets are excluded from Git version control.

## 3. Original Dataset Schema

| Attribute | Description |
|---|---|
| InvoiceNo | Transaction identifier |
| StockCode | Product identifier |
| Description | Product description |
| Quantity | Transaction quantity |
| InvoiceDate | Transaction date and time |
| UnitPrice | Unit price in GBP |
| CustomerID | Customer identifier |
| Country | Customer country |

## 4. Data Preparation Results

| Stage | Records |
|---|---:|
| Original dataset | 541,909 |
| Deduplicated dataset | 536,641 |
| Recommendation-ready merchandise dataset | 391,187 |

The final recommendation-ready dataset contains:

- 4,335 customers
- 3,660 products
- 18,405 invoices

Data preparation includes duplicate removal, customer
eligibility filtering, cancellation handling and exclusion
of non-merchandise transactions, including C2 carriage charges.

## 5. Temporal Partitioning

| Partition | Start (inclusive) | End (exclusive) | Records |
|---|---|---|---:|
| Training | 2010-12-01 | 2011-10-10 | 275,608 |
| Validation | 2011-10-10 | 2011-11-10 | 52,821 |
| Independent test | 2011-11-10 | 2011-12-10 | 62,758 |

Chronological partitioning supports evaluation of
subsequent-period purchase recommendations.

## 6. Directory Structure

- raw/: Original source dataset.
- interim/: Intermediate data preparation outputs.
- processed/: Prepared datasets for recommendation experiments.

Generated datasets are retained locally and excluded
from version control by default.

## 7. Reproducibility

The complete data preparation methodology, exploratory
data analysis, feature engineering and experimental
workflow are documented in:

[Capstone Research Notebook](../notebooks/Tanhueco_Pillar5_Capstone.ipynb)

## 8. Data Governance and Limitations

- Customer identifiers are treated as pseudonymous identifiers.
- Explicit product ratings are unavailable.
- Protected demographic attributes are unavailable.
- Historical transactions do not establish causal commercial uplift.
- Dataset use must respect the original source terms.
- Raw and processed datasets are not published in this repository.

## 9. Citation

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.
https://doi.org/10.24432/C5BW33
