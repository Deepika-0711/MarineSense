import pandas as pd
import matplotlib.pyplot as plt
import os

# 1. Load cleaned dataset
df = pd.read_csv(
    "data/cleaned_marine_water_quality.csv"
)

# Create folder for graphs
os.makedirs("visualization/graphs", exist_ok=True)

# 2. Basic dataset information
print("\nDATASET OVERVIEW")
print("Rows and columns:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

# 3. Statistical analysis
print("\nSTATISTICAL SUMMARY")
print(df.describe())

# 4. Check missing values
print("\nMISSING VALUES")
print(df.isnull().sum())

# 5. Histograms
df.hist(figsize=(12, 8), bins=5)
plt.suptitle("Marine Water Quality Distribution")
plt.tight_layout()

plt.savefig(
    "visualization/graphs/distribution.png"
)
plt.close()

# 6. Boxplots
df.plot(
    kind="box",
    subplots=True,
    layout=(2, 3),
    figsize=(12, 8),
    sharey=False
)

plt.suptitle("Marine Water Quality Boxplots")
plt.tight_layout()

plt.savefig(
    "visualization/graphs/boxplots.png"
)
plt.close()

# 7. Correlation analysis
correlation = df.corr(numeric_only=True)

print("\nCORRELATION MATRIX")
print(correlation)

plt.figure(figsize=(8, 6))

plt.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)

plt.colorbar(label="Correlation")

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=45
)

plt.yticks(
    range(len(correlation.columns)),
    correlation.columns
)

plt.title("Marine Water Quality Correlation")

plt.tight_layout()

plt.savefig(
    "visualization/graphs/correlation.png"
)
plt.close()

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Graphs saved in visualization/graphs/")