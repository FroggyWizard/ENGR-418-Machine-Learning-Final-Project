
# Okanagan Lake Bridge Traffic Volume Prediction

A supervised machine learning project for predicting hourly directional traffic volumes on the Okanagan Lake Bridge in Kelowna, British Columbia, Canada.

Developed as part of ENGR 418 at the University of British Columbia Okanagan, this project explores the application of machine learning to transportation engineering and traffic demand forecasting.

## Project Overview

Accurate traffic volume predictions can support transportation planning, infrastructure management, traffic operations, and congestion mitigation.

This project uses historical hourly traffic count data to develop a machine learning model capable of predicting northbound and southbound traffic volumes based on temporal and calendar-related features.

### Objectives

- Extract and consolidate historical traffic count data from monthly Excel reports.
- Develop an automated data processing and validation pipeline.
- Identify temporal patterns in directional traffic demand.
- Establish a historical average baseline for comparison.
- Train and evaluate supervised machine learning regression models.
- Investigate the effect of including year as a predictive feature.
- Evaluate model performance using previously unseen 2026 traffic data.

## Key Results

The selected gradient boosting model achieved the following results on the final January–June 2026 evaluation dataset:

| Metric | Historical Baseline | Gradient Boosting |
|---|---:|---:|
| MAE (vehicles/hour) | 223.9 | 169.4 |
| RMSE (vehicles/hour) | 308.3 | 255.1 |
| R² | 0.887 | 0.922 |
| WAPE | 17.8% | 13.5% |

The final model reduced mean absolute error by approximately **24.3%** compared with the historical average baseline.

## Dataset

Historical traffic count data was obtained from the British Columbia Ministry of Transportation's Traffic Data Program (TRADAS).

- **Traffic count station:** P-25-1NS
- **Location:** Okanagan Lake Bridge, Kelowna, BC
- **Earliest timestamp:** January 1, 2010
- **Latest timestamp:** June 30, 2026
- **Hourly records:** 96,855
- **Directional observations:** 193,710
- **Duplicate timestamps:** 0
- **Missing traffic values within available records:** 0
- **Temporal resolution:** One hour
- **Traffic measurements:** Northbound, southbound, and total vehicle volumes

The historical dataset contains gaps in annual and monthly coverage. Although all available records contain non-null traffic values and unique timestamps, the dataset does not represent a continuous hourly record between 2010 and 2026.

Original data source:

[BC Traffic Data Program — Station P-25-1NS](https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS)

Additional information is available in [Data Source Documentation](docs/DATA_SOURCE.md).

## Methodology

### 1. Data Extraction and Processing

Historical traffic data is provided in monthly Excel reports containing hourly traffic counts.

The Python data processing pipeline:

1. Reads monthly Excel files.
2. Identifies hourly traffic volume tables.
3. Extracts northbound, southbound, and total traffic counts.
4. Converts extracted values into timestamped records.
5. Checks for missing values and duplicate records.
6. Validates directional totals against reported roadway totals.
7. Consolidates the processed data into `bridge_hourly.csv`.

### 2. Feature Engineering

The following features are used to represent temporal and directional traffic patterns:

| Feature | Description |
|---|---|
| Hour | Hour of the day (0–23) |
| Day of week | Day of the week |
| Month | Month of the year |
| Year | Calendar year |
| Direction | Northbound or southbound |
| Holiday | British Columbia holiday indicator generated using the Python holidays package |
| Day before holiday | Indicator for the day preceding a holiday |
| Day after holiday | Indicator for the day following a holiday |

Two feature configurations are evaluated:

- Temporal and directional features without year.
- Temporal and directional features with year.

### 3. Historical Average Baseline

A historical average baseline is established by calculating mean traffic volumes grouped by:

- Traffic direction
- Day of the week
- Hour of the day

This provides a reference against which the machine learning models can be evaluated.

### 4. Machine Learning Model

The project uses the `HistGradientBoostingRegressor` algorithm from scikit-learn.

Histogram-based gradient boosting is used to capture nonlinear relationships between temporal features and hourly traffic volumes.

Two model configurations are evaluated to determine whether including calendar year improves predictive performance.

Both model configurations use a fixed random state of 42 to improve experimental reproducibility.

### 5. Dataset Partitioning

The dataset is partitioned into separate development and evaluation subsets.

| Dataset | Period | Observations |
|---|---|---:|
| Training | Available data through 2019, plus 2022 and 2024 | 150,270 |
| Validation | 2023 | 17,424 |
| Testing | 2025 | 17,424 |
| Final evaluation | January–June 2026 | 8,592 |
| **Total** | | **193,710** |

The model explicitly excludes 2020 and 2021, years for which no records are present in the processed dataset.

The validation dataset is used to select the preferred feature configuration. The 2025 test dataset provides an additional evaluation of model performance.

Because the training dataset includes 2024, the 2023 validation split is not a strictly chronological holdout.

Following model selection, the final model is retrained using the combined training, validation, and testing datasets before being evaluated on previously unseen 2026 traffic observations.



## Model Performance

Model performance is evaluated using four regression metrics:

| Metric | Description | Preferred Value |
|---|---|---|
| MAE | Mean Absolute Error (vehicles/hour) | Lower |
| RMSE | Root Mean Squared Error (vehicles/hour) | Lower |
| R² | Coefficient of Determination | Higher |
| WAPE | Weighted Absolute Percentage Error | Lower |

### Validation Results — 2023

| Model | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| Historical baseline | 202.184 | 287.449 | 0.899 | 16.569% |
| Gradient boosting without year | 173.300 | 248.378 | 0.925 | 14.202% |
| Gradient boosting with year | 112.508 | 177.025 | 0.962 | 9.220% |

### Testing Results — 2025

| Model | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| Historical baseline | 263.257 | 380.519 | 0.825 | 21.054% |
| Gradient boosting without year | 233.004 | 340.370 | 0.860 | 18.634% |
| Gradient boosting with year | 113.273 | 170.800 | 0.965 | 9.059% |

The model incorporating calendar year achieved the lowest validation MAE and was selected for final evaluation.

### Final Evaluation — January–June 2026

| Model | MAE | RMSE | R² | WAPE |
|---|---:|---:|---:|---:|
| Historical baseline | 223.9 | 308.3 | 0.887 | 17.8% |
| Gradient boosting with year | 169.4 | 255.1 | 0.922 | 13.5% |

Compared with the historical baseline, the selected model achieved:

- **24.3% reduction in MAE**
- **17.3% reduction in RMSE**
- **4.3 percentage point reduction in WAPE**
- **R² of 0.922**

These results demonstrate that incorporating nonlinear temporal relationships through gradient boosting improves hourly directional traffic volume prediction compared with the historical average baseline.

## Results and Visualizations

### Actual vs. Predicted Traffic Volumes

The following figure compares observed and predicted directional traffic volumes during the week beginning June 1, 2026.

![Actual vs. Predicted Traffic Volumes](Results/final_week.png)

### Prediction Error by Hour

The following figure illustrates how mean absolute prediction error varies throughout the day for each traffic direction.

![Prediction Error by Hour](Results/error_by_hour.png)

## Project Structure

```text
ENGR418_TrafficMLProject/
│
├── data/
│   └── Historical monthly Excel reports
│
├── docs/
│   ├── DATA_SOURCE.md
│   ├── DATA_MANIFEST.txt
│   └── DEVELOPMENT_HISTORY.md
│
├── Models/
│   └── model.py
│
├── Results/
│   ├── error_by_hour.png
│   └── final_week.png
│
├── main.py
├── inspect_file.py
├── tests.py
├── bridge_hourly.csv
├── requirements.txt
├── .gitignore
└── README.md
```

## Technologies Used

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Holidays
- xlrd
- openpyxl

## Installation and Usage

### 1. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Obtain the Historical Data

The original traffic reports and processed traffic dataset are not distributed with this repository pending confirmation of applicable data redistribution permissions.

Create a `data/` directory in the project root and download the required monthly traffic reports from the official source.

- [Original Traffic Data Source](https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS)
- [Data Source Documentation](docs/DATA_SOURCE.md)
- [Required Source Files](docs/DATA_MANIFEST.txt)

The data manifest lists the original report filenames used to develop and evaluate the model.


### 4. Process the Historical Data

Run the data extraction and validation pipeline from the project root:

```bash
python main.py
```

This generates the consolidated `bridge_hourly.csv` dataset.

### 5. Train and Evaluate the Model

```bash
python Models/model.py
```

The model script:

- Generates temporal and directional features.
- Establishes a historical average baseline.
- Trains gradient boosting regression models.
- Evaluates model performance.
- Selects the preferred feature configuration.
- Generates predictions for 2026.
- Saves performance visualizations in the `Results/` directory.


## Limitations

- Historical traffic data contains gaps in annual and monthly coverage.
- The January–June 2026 dataset contains 4,296 of the 4,344 expected hourly timestamps, leaving 48 expected hours unrepresented.
- The 2023 validation split is not strictly chronological because the training dataset includes observations from 2024.
- The model relies primarily on temporal and calendar-related features.
- External factors such as weather, collisions, construction, and special events are not explicitly represented.
- Traffic volumes are predicted rather than congestion levels, vehicle speeds, or travel times.
- Tree-based regression models have limitations when extrapolating long-term traffic growth beyond the training period.
- Model performance may vary when applied to other traffic count stations or future years.

## Future Improvements

Potential extensions of this project include:

- Incorporating population growth projections, demographic trends, and land-use changes to improve long-term traffic demand forecasting.
- Incorporating weather and road condition data.
- Including construction, incident, and special event information.
- Comparing additional machine learning regression algorithms.
- Implementing rolling-window and time-series cross-validation.
- Evaluating model performance at additional traffic count stations.
- Extending the model to predict congestion and roadway performance indicators where appropriate data is available.

## Development History

The project's development process, technical decisions, and challenges are documented in:

[Development History](docs/DEVELOPMENT_HISTORY.md)

## Academic Context

**Institution:** University of British Columbia Okanagan

**Course:** ENGR 418

**Discipline:** Civil Engineering

**Application:** Transportation Engineering and Applied Machine Learning

## Ownership and Usage

This repository documents an individual academic project completed as part of ENGR 418 at the University of British Columbia Okanagan.

The project was developed by Hector Richard-Guerrero with AI-assisted programming, debugging, and documentation support.

This repository is maintained as a private academic and professional engineering portfolio project.

No open-source licence is granted. 

Third-party traffic data remains subject to the applicable terms and conditions of its original provider.


## Acknowledgements

Historical traffic count data was obtained from the Province of British Columbia's Traffic Data Program.

This project was developed for academic and educational purposes.
