import os
import numpy as np
import pandas as pd
import holidays
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

os.makedirs("Results", exist_ok=True)

# ---------- load and reshape: one row per hour per direction ----------
wide = pd.read_csv("bridge_hourly.csv", parse_dates=["timestamp"])
long = wide.melt(id_vars="timestamp", value_vars=["north", "south"],
                 var_name="direction", value_name="volume").dropna()
long["is_south"] = (long["direction"] == "south").astype(int)

# ---------- features ----------
ts = long["timestamp"]
d = ts.dt.normalize()
long["year"] = ts.dt.year
long["month"] = ts.dt.month
long["dow"] = ts.dt.dayofweek
long["hour"] = ts.dt.hour

bc = holidays.Canada(subdiv="BC", years=range(2010, 2027))
hol = set(bc.keys())
long["is_holiday"] = d.dt.date.isin(hol).astype(int)
long["is_day_before_holiday"] = (d + pd.Timedelta(days=1)).dt.date.isin(hol).astype(int)
long["is_day_after_holiday"] = (d - pd.Timedelta(days=1)).dt.date.isin(hol).astype(int)

BASE = ["hour", "dow", "month", "is_holiday",
        "is_day_before_holiday", "is_day_after_holiday", "is_south"]
FEATURE_SETS = {"no year": BASE, "with year": BASE + ["year"]}

# ---------- time-based split (COVID years 2020-2021 left out) ----------
long = long[~long["year"].isin([2020, 2021])]
train = long[(long["year"] <= 2019) | (long["year"].isin([2022, 2024]))]
val = long[long["year"] == 2023]
test = long[long["year"] == 2025]
final = long[long["year"] == 2026]
print("rows -> train:", len(train), "| val:", len(val), "| test:", len(test), "| final:", len(final))

# ---------- helpers ----------
def metrics(y, p):
    mae = mean_absolute_error(y, p)
    rmse = np.sqrt(mean_squared_error(y, p))
    wape = 100 * np.abs(y - p).sum() / y.sum()  # average % error, weighted by traffic
    return mae, rmse, r2_score(y, p), wape


def fit_baseline(df):
    return df.groupby(["is_south", "dow", "hour"])["volume"].mean().rename("pred")


def predict_baseline(tbl, df):
    return df.join(tbl, on=["is_south", "dow", "hour"])["pred"]


# ---------- train on the training years, evaluate on validation and test ----------
base_tbl = fit_baseline(train)
models = {
    name: HistGradientBoostingRegressor(random_state=42).fit(train[f], train["volume"])
    for name, f in FEATURE_SETS.items()
}

rows = []
for split_name, df in [("validation 2023", val), ("test 2025", test)]:
    rows.append((split_name, "baseline (dir x weekday x hour)",
                 *metrics(df["volume"], predict_baseline(base_tbl, df))))
    for name, f in FEATURE_SETS.items():
        rows.append((split_name, f"gradient boosting, {name}",
                     *metrics(df["volume"], models[name].predict(df[f]))))

res = pd.DataFrame(rows, columns=["split", "model", "MAE", "RMSE", "R2", "WAPE %"])
print(res.round(3).to_string(index=False))

# ---------- pick the feature set with the lowest validation MAE ----------
best = min(FEATURE_SETS, key=lambda n: mean_absolute_error(
    val["volume"], models[n].predict(val[FEATURE_SETS[n]])))
feats = FEATURE_SETS[best]
print("\nbest feature set on validation:", best)

# ---------- final prediction: retrain on everything before 2026 ----------
pre_final = pd.concat([train, val, test])
final_model = HistGradientBoostingRegressor(random_state=42).fit(pre_final[feats], pre_final["volume"])
final_pred = final_model.predict(final[feats])
final_base = predict_baseline(fit_baseline(pre_final), final)

print("\nFINAL PREDICTION, Jan-Jun 2026")
print("baseline        MAE=%.1f  RMSE=%.1f  R2=%.3f  WAPE=%.1f%%" % metrics(final["volume"], final_base))
print("gradient boost  MAE=%.1f  RMSE=%.1f  R2=%.3f  WAPE=%.1f%%" % metrics(final["volume"], final_pred))

# ---------- plot 1: one week of June 2026, actual vs predicted ----------
start = pd.Timestamp("2026-06-01")
wk = final[(final["timestamp"] >= start) & (final["timestamp"] < start + pd.Timedelta(days=7))]
fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
for ax, (is_south, name) in zip(axes, [(0, "Northbound"), (1, "Southbound")]):
    w = wk[wk["is_south"] == is_south].sort_values("timestamp")
    ax.plot(w["timestamp"], w["volume"], label="actual")
    ax.plot(w["timestamp"], final_model.predict(w[feats]), label="predicted")
    ax.set_title(f"{name}, week of June 1, 2026")
    ax.set_ylabel("vehicles per hour")
    ax.legend()
plt.tight_layout()
plt.savefig("Results/final_week.png", dpi=150)

# ---------- plot 2: average absolute error by hour of day (final period) ----------
err = (final.assign(abs_err=(final["volume"] - final_pred).abs())
            .groupby(["hour", "direction"])["abs_err"].mean().unstack())
err.plot(figsize=(10, 4), ylabel="mean absolute error (vehicles/hour)", title="Error by hour, Jan-Jun 2026")
plt.tight_layout()
plt.savefig("Results/error_by_hour.png", dpi=150)

plt.show()