"""Optional source example for the EDA lecture. Uses the published aggregate CSV."""
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler

URL = "https://raw.githubusercontent.com/ZeqingBao/ai-formulation-teaching/cb611bf24e69860ad34bd2e6736cbb71ad4b23bb/data/nano_aggregated.csv"
df = pd.read_csv(URL)
valid = df[df["Formulation Quality"] == 1]
valid["Size"].hist(bins=12)
valid.plot.scatter(x="Drug", y="Size")
print(valid[["Drug", "Size"]].corr())

# Illustrative scaling only: Size is a measured outcome, not a design-time predictor.
X = valid[["Drug", "Size"]]
for scaler in [StandardScaler(), MinMaxScaler(), RobustScaler()]:
    print(type(scaler).__name__, scaler.fit_transform(X)[:5])
