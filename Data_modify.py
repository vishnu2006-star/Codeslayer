import pandas as pd

# Replace with your dataset file path
df = pd.read_csv("indoor_data.csv")

# Show first 5 rows to check columns
print(df.head())

# Select columns 2, 3, 4 (index 1, 2, 3)
df_selected = df.iloc[:, [2,3, 4, 5]]

# Optional: rename columns for clarity
df_selected.columns = ['MQ135(CO)','MQ135(NH3)', 'Temperature', 'Humidity',]  # Example names

# Check the result
print(df_selected.head())

df_selected.to_csv("selected_air_quality_dataset.csv", index=False)
print("Saved new dataset with only the required fields!")


