
# Data Source and Documentation

## 1. Original Data Source

The historical traffic volume data used in this project was obtained from the Province of British Columbia's Traffic Data Program.

The Traffic Data Program collects traffic information across British Columbia to support transportation planning, infrastructure design, traffic operations, and road network management.

| Property | Description |
|---|---|
| Data provider | Province of British Columbia |
| Program | Traffic Data Program |
| Station ID | P-25-1NS |
| Station name | Okanagan Lake Bridge |
| Location | South end of Okanagan Lake Bridge, Kelowna, BC |
| Highway | Highway 97 |
| Data type | Hourly traffic volume |
| Original file format | Microsoft Excel (.xls) |
| Processed file format | Comma-separated values (.csv) |
| Temporal resolution | One hour |
| Units | Vehicles per hour |

### Official Sources

- [Traffic Data Program](https://www.th.gov.bc.ca/trafficData/index.html)
- [Okanagan Lake Bridge Traffic Count Station](https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS)
- [Traffic Reports User Documentation](https://www.th.gov.bc.ca/trafficdata/documents/TrafficReportsUserDocumentation_2019May16.pdf)

## 2. Historical Data Coverage

The processed dataset spans January 1, 2010, through June 30, 2026.

The dataset contains 96,855 unique hourly records, corresponding to 193,710 directional traffic observations.

Historical coverage is discontinuous, with some years and months missing from the available dataset.

| Year | Available Hourly Records |
|---|---:|
| 2010 | 8,760 |
| 2011 | 7,968 |
| 2012 | 8,544 |
| 2013 | 0 |
| 2014 | 744 |
| 2015 | 0 |
| 2016 | 8,760 |
| 2017 | 8,736 |
| 2018 | 8,712 |
| 2019 | 5,784 |
| 2020 | 0 |
| 2021 | 0 |
| 2022 | 8,391 |
| 2023 | 8,712 |
| 2024 | 8,736 |
| 2025 | 8,712 |
| 2026 | 4,296 |
| **Total** | **96,855** |

A value of zero indicates that no records for that year are present in the processed project dataset. It does not necessarily indicate that the original traffic monitoring station was inactive or that data is unavailable from the provider.

### 2026 Data Coverage

| Month | Expected Hours | Available Hours | Difference |
|---|---:|---:|---:|
| January | 744 | 744 | 0 |
| February | 672 | 672 | 0 |
| March | 744 | 720 | 24 |
| April | 720 | 696 | 24 |
| May | 744 | 744 | 0 |
| June | 720 | 720 | 0 |
| **Total** | **4,344** | **4,296** | **48** |

The January–June 2026 evaluation dataset contains approximately 98.9% of the expected hourly timestamps under a nominal 24-hour-per-day calendar.

## 3. Raw Data Organization

The original monthly traffic reports are stored locally in the `data/` directory.

Files follow a year-month naming convention:

```text
data/
├── 2010-01.xls
├── 2010-02.xls
├── 2010-03.xls
├── ...
└── YYYY-MM.xls
```

The raw Excel reports contain hourly traffic volume tables for individual traffic directions and combined roadway traffic.

The original project data collection contains 134 monthly Excel files, occupying approximately 61 MB of local storage.

## 4. Data Acquisition

To obtain the original traffic reports:

1. Navigate to the official Okanagan Lake Bridge traffic count station webpage.
2. Select the appropriate traffic volume report type.
3. Select the desired year and month.
4. Download the available monthly hourly traffic volume report.
5. Save the report in the local `data/` directory.
6. Rename the file using the `YYYY-MM.xls` naming convention where appropriate.
7. Repeat for the required historical periods.

The availability of historical reports may vary by year and month.

To reproduce the published model results exactly, the same collection of source reports used in the original project is required.

## 5. Data Processing Pipeline

The `main.py` script converts the original monthly Excel reports into a consolidated hourly traffic dataset.

The processing workflow consists of:

1. Loading monthly Excel reports.
2. Identifying hourly traffic volume tables.
3. Extracting calendar dates and hourly vehicle counts.
4. Standardizing traffic direction labels.
5. Converting extracted records into timestamps.
6. Combining records from multiple source files.
7. Checking for missing values and duplicate records.
8. Comparing directional traffic totals with reported roadway totals.
9. Restructuring the dataset into a wide-format table.
10. Exporting the consolidated dataset as `bridge_hourly.csv`.

The processing pipeline can be executed from the project root using:

```bash
python main.py
```

## 6. Processed Dataset Structure

The processed dataset, `bridge_hourly.csv`, contains the following fields:

| Column | Data Type | Description | Units |
|---|---|---|---|
| timestamp | Datetime | Date and hour of the traffic observation | YYYY-MM-DD HH:MM:SS |
| north | Numeric | Northbound traffic volume | Vehicles/hour |
| south | Numeric | Southbound traffic volume | Vehicles/hour |
| total | Numeric | Combined roadway traffic volume | Vehicles/hour |

Each row represents one hourly observation.

The machine learning pipeline subsequently converts the northbound and southbound columns into separate directional observations.

The total traffic volume column is retained in the processed dataset but is not used as a predictive feature in the machine learning model.

## 7. Data Quality and Validation

The processed dataset was evaluated for:

- Missing traffic volume values.
- Duplicate timestamps.
- Missing historical periods.
- Availability of directional traffic measurements.
- Consistency between directional and combined roadway traffic volumes.

The final processed dataset contains:

| Validation Check | Result |
|---|---:|
| Total hourly records | 96,855 |
| Unique timestamps | 96,855 |
| Duplicate timestamps | 0 |
| Missing northbound values | 0 |
| Missing southbound values | 0 |
| Missing total traffic values | 0 |

Although all available processed records contain non-null traffic measurements, gaps remain in historical timestamp coverage.

These validation checks do not independently establish the accuracy of every original traffic measurement.

## 8. Machine Learning Dataset Partitioning

The processed dataset is divided into development and evaluation subsets according to calendar year.

| Subset | Period | Directional Observations |
|---|---|---:|
| Training | Available data through 2019, plus 2022 and 2024 | 150,270 |
| Validation | 2023 | 17,424 |
| Testing | 2025 | 17,424 |
| Final evaluation | January–June 2026 | 8,592 |
| **Total** | | **193,710** |

The model explicitly excludes 2020 and 2021.

Following model selection, the final model is retrained using the combined training, validation, and testing datasets before evaluation on 2026 observations.

## 9. Data Limitations

Several missing daily records coincide with daylight saving time transition dates. This suggests a possible relationship between timestamp coverage and the handling of clock changes in the original reports or data processing pipeline. The exact cause has not been independently established.

The dataset has several limitations that should be considered when interpreting model performance:

- Historical coverage is incomplete.
- Some expected hourly timestamps are absent.
- The dataset represents a single traffic monitoring location.
- Traffic volume measurements do not directly describe congestion, travel time, or vehicle speed.
- External influences such as weather, collisions, construction, and special events are not explicitly included.
- Changes in traffic monitoring equipment or reporting procedures may affect historical consistency.
- Original measurement accuracy is dependent on the data provider's collection and reporting procedures.

## 10. Data Ownership and Licensing

The original traffic data was obtained from the Province of British Columbia's Traffic Data Program.

This project does not claim ownership of the original government traffic reports.

An explicit redistribution licence for the specific monthly traffic reports used in this project has not been confirmed.

Consequently, the original Excel reports and consolidated traffic dataset are excluded from the public repository pending clarification of applicable redistribution permissions.

Users should obtain the original data directly from the official government source and comply with the applicable terms of use.

Any software licence applied to the original project code does not automatically extend to third-party datasets.

## 11. Attribution

Data source: Province of British Columbia, Traffic Data Program, Okanagan Lake Bridge traffic monitoring station P-25-1NS.

Historical data was processed and analyzed for an academic machine learning project developed as part of ENGR 418 at the University of British Columbia Okanagan.

The analysis, interpretations, and machine learning results are independent academic work and do not represent an official assessment or endorsement by the Province of British Columbia.
