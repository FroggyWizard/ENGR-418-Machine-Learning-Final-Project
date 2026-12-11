import re
import numpy as np
import pandas as pd
from pathlib import Path

TITLE_RE = re.compile(r"^(.*?)[\s,]*Monthly Hourly Volume for\s+([A-Za-z]+\s+\d{4})", re.IGNORECASE)
HOUR_RE = re.compile(r"^(\d{1,2}):00$")

TABLE_MAP = {
    "Roadway": "total", "Road": "total",
    "Pos Dir": "north", "N": "north",
    "Neg Dir": "south", "S": "south",
}


def cell_text(v):
    return "" if pd.isna(v) else str(v).strip()


def to_number(v):
    """Cell -> float. Handles numbers stored as text with commas, like '12,617'."""
    if pd.isna(v):
        return np.nan
    try:
        return float(str(v).replace(",", "").strip())
    except ValueError:
        return np.nan


def to_day(v):
    n = to_number(v)
    if np.isnan(n) or n != int(n) or not 1 <= n <= 31:
        return None
    return int(n)


def parse_sheet(sheet):
    """Find every hourly table on a sheet (any report layout) and return them in long format."""
    vals = sheet.values
    n_rows = len(vals)

    # 1) table titles: the title text may be split across several cells in one row
    titles = []
    for r in range(n_rows):
        text = " ".join(t for t in (cell_text(v) for v in vals[r]) if t)
        m = TITLE_RE.search(text)
        if m:
            titles.append((r, m.group(1).strip(" ,"), m.group(2)))

    records = []
    for i, (title_row, table_name, period) in enumerate(titles):
        end = titles[i + 1][0] if i + 1 < len(titles) else n_rows
        month_start = pd.to_datetime(period, format="%B %Y")

        # 2) header row: first row after the title with at least 20 "HH:00" labels
        hour_cols, header_row = None, None
        for r in range(title_row + 1, end):
            found = {}
            for c, v in enumerate(vals[r]):
                m = HOUR_RE.match(cell_text(v))
                if m:
                    found[c] = int(m.group(1))
            if len(found) >= 20:
                hour_cols, header_row = found, r
                break
        if hour_cols is None:
            continue

        # 3) day rows (column 1 holds the day number), until the "Month Total" row
        for r in range(header_row + 1, end):
            row = vals[r]
            if any(cell_text(v) == "Month Total" for v in row):
                break
            day = to_day(row[1])
            if day is None:
                continue  # blank spacer rows, page footers, etc.
            date = month_start + pd.Timedelta(days=day - 1)
            for c, hour in hour_cols.items():
                records.append({
                    "table": table_name,
                    "date": date,
                    "hour": hour,
                    "volume": to_number(row[c]),
                })

    df = pd.DataFrame(records)
    if not df.empty:
        df["timestamp"] = df["date"] + pd.to_timedelta(df["hour"], unit="h")
        df = df.drop(columns=["date", "hour"])
    return df


def load_all(folder="data"):
    frames = []
    files = sorted(Path(folder).glob("*.xls*"))
    print("number of files found:", len(files))
    for f in files:
        sheets = pd.read_excel(f, header=None, sheet_name=None)
        n = 0
        for name, sheet in sheets.items():
            df = parse_sheet(sheet)
            df["source_file"] = f.name
            n += len(df)
            frames.append(df)
        if n == 0:
            print("WARNING: no tables parsed in", f.name)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    df = load_all("data")

    # keep only total / north / south (drops the lane tables)
    df = df[df["table"].isin(TABLE_MAP)].copy()
    df["table"] = df["table"].map(TABLE_MAP)

    # --- row-count checks ---
    g = df.groupby(["source_file", "table"])["timestamp"].agg(["size", "min"]).reset_index()
    g["expected"] = g["min"].dt.days_in_month * 24
    problems = g[g["size"] != g["expected"]]
    print("files/tables with unexpected row counts:", len(problems))
    if len(problems):
        print(problems[["source_file", "table", "size", "expected"]].to_string())

    for f in problems["source_file"].unique():
        sub = df[(df["source_file"] == f) & (df["table"] == "total")]
        first = sub["timestamp"].min().to_period("M").to_timestamp()
        expected_days = pd.date_range(first, periods=first.days_in_month, freq="D")
        present = pd.DatetimeIndex(sub["timestamp"].dt.normalize().unique())
        print(f, "missing days:", [d.date() for d in expected_days.difference(present)])

    tables_per_file = df.groupby("source_file")["table"].nunique()
    print("files without all 3 tables (total/north/south):", int((tables_per_file != 3).sum()))

    # --- blanks and duplicates ---
    blanks = df[df["volume"].isna()]
    print("blank hourly values in raw data:", len(blanks))
    if len(blanks):
        print(blanks.groupby(["source_file", blanks["timestamp"].dt.date]).size().to_string())

    # duplicates would silently get averaged in the pivot, so check first
    print("duplicate rows:", df.duplicated(["table", "timestamp"]).sum())

    wide = (
        df.pivot_table(index="timestamp", columns="table", values="volume")
          .reset_index()
    )

    cover = (
        wide.assign(year=wide["timestamp"].dt.year, month=wide["timestamp"].dt.month)
            .groupby(["year", "month"]).size().unstack(fill_value=0)
            .reindex(index=range(2010, 2027), columns=range(1, 13), fill_value=0)
    )
    print((cover > 0).astype(int).to_string())

    # validation: total should equal north + south every hour
    bad = wide[(wide["total"] - (wide["north"] + wide["south"])).abs() > 1]
    print("hours where total != north + south:", len(bad))
    print(wide.isna().sum())

    # --- yearly summary: hours of data and average hourly total ---
    yearly = wide.groupby(wide["timestamp"].dt.year)["total"].agg(["count", "mean"]).round(0)
    print(yearly)

    # --- direction check by year: north should peak at 7 AM and south at 4 PM ---
    """
    wk = wide[wide["timestamp"].dt.dayofweek < 5].copy()
    wk["year"] = wk["timestamp"].dt.year
    wk["hour"] = wk["timestamp"].dt.hour
    am = wk[wk["hour"] == 7].groupby("year")[["north", "south"]].mean()
    pm = wk[wk["hour"] == 16].groupby("year")[["north", "south"]].mean()
    ok = (am["north"] > am["south"]) & (pm["south"] > pm["north"])
    print("years where the direction pattern looks reversed:", list(ok.index[~ok]))
    """

    wide.to_csv("bridge_hourly.csv", index=False)