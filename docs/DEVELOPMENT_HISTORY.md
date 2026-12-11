
# Project Development History

## Overview

This document provides a retrospective account of the development of the Okanagan Lake Bridge Traffic Volume Prediction project.

The project was developed as part of ENGR 418 at the University of British Columbia Okanagan, with a focus on applying supervised machine learning to a civil and transportation engineering problem.

The initial development took place before Git version control was introduced. Consequently, this document describes the major development milestones, technical decisions, and challenges rather than presenting a reconstructed commit history.

## Phase 1 — Project Definition

### Objective

Develop a supervised machine learning model capable of predicting hourly directional traffic volumes using historical traffic count data.

### Engineering Motivation

Traffic demand prediction has applications in:

- Transportation infrastructure planning.
- Traffic operations and management.
- Roadway capacity assessment.
- Identification of recurring traffic demand patterns.
- Long-term transportation planning.

The Okanagan Lake Bridge was selected as the study location because of its relevance to the regional transportation network in Kelowna, British Columbia.

### Technical Scope

The project was designed around a Python-based workflow that could perform data processing, model training, evaluation, and visualization without requiring external simulation software.

## Phase 2 — Data Acquisition

Historical traffic volume reports were obtained from the Province of British Columbia's Traffic Data Program.

The selected monitoring station was P-25-1NS, located at the Okanagan Lake Bridge.

A total of 134 monthly Excel reports were collected for local processing.

### Challenges

- Historical reports were distributed across individual monthly files.
- The original reports were formatted for human interpretation rather than direct machine learning applications.
- Traffic measurements were separated into directional and combined roadway tables.
- Historical coverage was incomplete.

These characteristics required the development of an automated data extraction and processing pipeline.

## Phase 3 — Exploratory Data Inspection

Initial development focused on understanding the structure of the original Excel reports.

The `inspect_file.py` utility was used to examine the source file structure.

An early parsing and validation implementation was developed in `tests.py`.

The exploratory work focused on:

- Identifying traffic volume table headings.
- Locating hourly column headers.
- Extracting daily traffic observations.
- Distinguishing directional traffic measurements.
- Understanding missing and irregular historical records.

This work established the basis for the more comprehensive data processing implementation in `main.py`.

## Phase 4 — Automated Data Processing

The primary data processing pipeline was implemented in `main.py`.

The pipeline was designed to process multiple monthly reports and consolidate them into a consistent dataset.

### Major Implementation Features

- Automated discovery of Excel source files.
- Regular expression-based identification of traffic volume tables.
- Extraction of hourly traffic counts.
- Standardization of directional labels.
- Conversion of calendar information into timestamps.
- Consolidation of observations across multiple files.
- Restructuring of extracted observations into a wide-format dataset.
- Export of the processed dataset to `bridge_hourly.csv`.

### Data Validation

Validation checks were incorporated to investigate:

- Missing hourly traffic values.
- Missing days and historical periods.
- Duplicate observations.
- Missing directional tables.
- Consistency between directional and combined traffic volumes.

The final processed dataset contains 96,855 unique hourly records with no null traffic volume values or duplicate timestamps.

Historical timestamp coverage remains incomplete and is documented separately.

## Phase 5 — Feature Engineering

The processed traffic dataset was transformed into a machine learning-compatible format.

Each hourly record was separated into northbound and southbound observations, producing a total of 193,710 directional observations.

Temporal and calendar-related features were developed to represent recurring traffic patterns.

### Implemented Features

- Hour of the day.
- Day of the week.
- Month of the year.
- Calendar year.
- Traffic direction.
- British Columbia holiday indicator.
- Day-before-holiday indicator.
- Day-after-holiday indicator.

Holiday information was generated using the Python `holidays` package.

Two feature configurations were established to investigate whether calendar year improved predictive performance.

## Phase 6 — Baseline Model Development

A historical average baseline was developed before evaluating the machine learning models.

The baseline predicts traffic volume using historical mean values grouped by:

- Traffic direction.
- Day of the week.
- Hour of the day.

### Purpose

The baseline provides a reference for evaluating whether a more complex machine learning algorithm offers a meaningful improvement over recurring historical traffic patterns.

This comparison helps establish the practical value of the machine learning approach.

## Phase 7 — Supervised Machine Learning

The machine learning implementation was developed in `Models/model.py`.

The selected algorithm was the histogram-based gradient boosting regressor available through scikit-learn.

Two model configurations were evaluated:

1. Gradient boosting without calendar year.
2. Gradient boosting with calendar year.

Both configurations used a fixed random state of 42.

### Model Selection

The preferred feature configuration was selected based on validation mean absolute error.

The model incorporating calendar year achieved the lowest validation MAE and was selected for final evaluation.

## Phase 8 — Model Evaluation

The directional dataset was divided into the following subsets:

| Subset | Period | Observations |
|---|---|---:|
| Training | Available data through 2019, plus 2022 and 2024 | 150,270 |
| Validation | 2023 | 17,424 |
| Testing | 2025 | 17,424 |
| Final evaluation | January–June 2026 | 8,592 |
| Total | | 193,710 |

The model explicitly excludes 2020 and 2021.

Model performance was evaluated using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Coefficient of Determination (R²).
- Weighted Absolute Percentage Error (WAPE).

The 2023 validation split was used for feature configuration selection, while the 2025 test split provided an additional evaluation.

The selected model was subsequently retrained using all development observations before being evaluated on the 2026 dataset.

## Phase 9 — Final Prediction and Visualization

The final model was evaluated against observed traffic volumes from January through June 2026.

### Final Performance

| Metric | Historical Baseline | Gradient Boosting |
|---|---:|---:|
| MAE (vehicles/hour) | 223.9 | 169.4 |
| RMSE (vehicles/hour) | 308.3 | 255.1 |
| R² | 0.887 | 0.922 |
| WAPE | 17.8% | 13.5% |

The final gradient boosting model achieved:

- A 24.3% reduction in MAE.
- A 17.3% reduction in RMSE.
- A 4.3 percentage point reduction in WAPE.
- An R² of 0.922.

Two visualizations were generated to support interpretation of model performance:

- Actual versus predicted directional traffic volumes during the week beginning June 1, 2026.
- Mean absolute prediction error by hour and traffic direction.

These figures are stored in the `Results/` directory.

## Phase 10 — Reproducibility and Repository Preparation

Following completion of the academic project, the repository was prepared for professional presentation and future development.

### Dependency Management

The original Python environment contained numerous packages unrelated to the final implementation.

The dependency list was reduced to the seven direct project dependencies:

- pandas
- numpy
- scikit-learn
- matplotlib
- holidays
- xlrd
- openpyxl

Specific package versions were recorded to improve reproducibility.

### Dataset Verification

During repository preparation, an inconsistency was identified between an earlier model output and the current processed dataset.

The earlier model output reported 133,488 training observations, while the current dataset and model partitioning logic indicated 150,270 training observations.

The difference corresponded to the number of directional observations available for 2022.

The processed dataset was checked for:

- Annual record counts.
- Missing traffic volume values.
- Duplicate timestamps.
- Valid directional observation counts.
- Consistency with the model's dataset partitioning logic.

The model was rerun using the current processed dataset, confirming the correct training size of 150,270 observations.

The published performance metrics were updated to correspond to this verified model run.

### Documentation

The following documentation was prepared:

- `README.md` — Project overview, methodology, results, and usage instructions.
- `docs/DATA_SOURCE.md` — Data provenance, processing, quality, and licensing considerations.
- `docs/DATA_MANIFEST.txt` — List of the original source report filenames.
- `docs/DEVELOPMENT_HISTORY.md` — Retrospective development history.

### Data Redistribution

Because an explicit redistribution licence for the original traffic reports had not been confirmed, the raw and processed datasets were excluded from the planned public repository.

The official data source and source file manifest were documented to support independent reproduction.

### Version Control

Git version control was introduced after the original academic development phase.

The repository's initial commits therefore represent the documented project at the time of repository preparation rather than the original chronological development process.

## Key Technical Decisions

| Decision | Rationale |
|---|---|
| Python-based implementation | Supports a standalone data processing and machine learning workflow |
| Automated Excel parsing | Enables consistent processing of numerous historical reports |
| CSV intermediate dataset | Separates data extraction from machine learning development |
| Directional traffic prediction | Preserves differences between northbound and southbound traffic patterns |
| Calendar-based features | Represents recurring temporal traffic demand patterns |
| Historical average baseline | Provides a meaningful performance reference |
| Gradient boosting regression | Captures nonlinear relationships between predictive features and traffic volume |
| Comparison of year feature configurations | Evaluates the predictive contribution of calendar year |
| Separate 2026 evaluation dataset | Evaluates the final model against observations excluded from development |
| Fixed random state | Improves experimental reproducibility |

## Lessons Learned

The development of this project illustrates several important considerations in applied machine learning:

- Data extraction and preparation can require substantial effort before model training begins.
- Historical data should be examined for missing values, duplicate observations, and incomplete temporal coverage.
- A simple baseline is important for determining whether a machine learning model provides meaningful improvements.
- Feature selection can significantly influence predictive performance.
- Validation strategies should reflect the temporal nature of transportation data.
- Strong predictive performance does not eliminate limitations associated with incomplete datasets or omitted explanatory variables.
- Reproducibility requires consistent datasets, documented dependencies, and clearly defined evaluation procedures.


## Current Project Status

The core academic implementation is complete.

The project includes a working data processing pipeline, supervised machine learning models, a historical baseline, performance evaluation, and result visualizations.

Repository preparation focuses on documentation, reproducibility, responsible data attribution, and version control.

## Potential Future Development

Future development may include:

- Strictly chronological and rolling-window validation.
- Additional machine learning regression algorithms.
- Hyperparameter optimization.
- Automated unit tests for the data processing pipeline.
- Population growth projections and demographic information.
- Weather and road condition data.
- Construction, collision, and special event information.
- Evaluation at additional traffic monitoring stations.
- Interactive traffic prediction dashboards.
- Long-term traffic demand forecasting.
- Extension to congestion, speed, and travel time prediction where suitable data is available.