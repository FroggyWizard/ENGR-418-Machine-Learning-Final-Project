import pandas as pd
from pathlib import Path

MARKER = ", Monthly Hourly Volume for "

def to_int(x):
    try:
        return int(float(str(x).strip()))
    except ValueError:
        return None

def parse_sheet(sheet):
    """Find every hourly table on a sheet and return them in long format."""
    records = []
    title_rows = sheet.index[sheet[0].astype(str).str.contains(MARKER, na=False)]

    for start in title_rows:
        table_name, period = str(sheet.loc[start, 0]).split(MARKER)
        month_start = pd.to_datetime(period.strip(), format="%B %Y")

        # header row: first row after the title with "0:00" in column 2
        hdr_candidates = sheet.index[
            (sheet.index > start) & (sheet[2].astype(str).str.strip() == "0:00")
        ]
        if len(hdr_candidates) == 0:
            continue
        r = hdr_candidates[0] + 1

        # data rows continue while column 1 holds a day number
        while r in sheet.index and to_int(sheet.loc[r, 1]) is not None:
            day = to_int(sheet.loc[r, 1])
            values = pd.to_numeric(sheet.loc[r, 2:25], errors="coerce").values
            for hour, v in enumerate(values):
                records.append({
                    "table": table_name.strip(),
                    "timestamp": month_start + pd.Timedelta(days=day - 1, hours=hour),
                    "volume": v,
                })
            r += 1

    return pd.DataFrame(records)

def load_all(folder="data"):
    frames = []
    files = sorted(Path(folder).glob("*.xls*"))
    print("files found:", [f.name for f in files])
    for f in files:
        sheets = pd.read_excel(f, header=None, sheet_name=None)
        n = 0
        for name, sheet in sheets.items():
            df = parse_sheet(sheet)
            df["source_file"] = f.name
            n += len(df)
            frames.append(df)
        print(f"{f.name}: {n} rows parsed")
    return pd.concat(frames, ignore_index=True)

if __name__ == "__main__":
    df = load_all("data")
    print("blank hourly values in raw data:", df["volume"].isna().sum())
    blanks = df[df["volume"].isna()]
    print(blanks.groupby(["source_file", blanks["timestamp"].dt.date]).size())

    # duplicates would silently get averaged in the pivot, so check first
    print("duplicate rows:", df.duplicated(["table", "timestamp"]).sum())

    wide = (
        df.pivot_table(index="timestamp", columns="table", values="volume")
          .rename(columns={"Neg Dir": "south", "Pos Dir": "north", "Roadway": "total"})
          .reset_index()
    )

    # validation: total should equal north + south every hour
    bad = wide[(wide["total"] - (wide["north"] + wide["south"])).abs() > 1]
    print("hours where total != north + south:", len(bad))
    print(wide.isna().sum())

    # direction sanity check: average weekday volume by hour
    wk = wide[wide["timestamp"].dt.dayofweek < 5]
    print(wk.groupby(wk["timestamp"].dt.hour)[["north", "south"]].mean().round(0))

    # rows per file (should be 3 tables x 24 x days in the month, e.g. 2232 for 31 days)
    print(df.groupby("source_file").size())

    wide.to_csv("bridge_hourly.csv", index=False)