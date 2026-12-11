import pandas as pd

sheet = pd.read_excel("data/2026-04.xls", header=None)
col1 = sheet[1].dropna().astype(str).str.strip()
print(col1[~col1.str.fullmatch(r"\d{1,2}(\.0)?")].unique())