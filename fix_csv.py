import pandas as pd

# Read the original malformed file
df = pd.read_csv("data.csv", header=None)

# Remove surrounding quotes from every line
df[0] = df[0].str.strip('"')

# Split into columns
df = df[0].str.split(",", expand=True)

# First row contains headers
df.columns = df.iloc[0]

# Remove header row from data
df = df.iloc[1:].reset_index(drop=True)

# Convert numeric columns
for col in df.columns:
    if col != "timestamp":
        df[col] = pd.to_numeric(df[col])

# Save corrected file
df.to_csv("data_fixed.csv", index=False)

print(df.head())
print(df.columns.tolist())
print("Saved as data_fixed.csv")