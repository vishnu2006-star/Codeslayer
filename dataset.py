import pandas as pd

# -----------------------------
# Step 1: Load your dataset
# -----------------------------
df = pd.read_csv("dataset_with_condition.csv")  # Replace with your CSV path
print("Original dataset:")
print(df.head())

# -----------------------------
# Step 2: Select relevant columns
# -----------------------------
# Assuming your CSV columns are: Temperature, Humidity, MQ135
df_selected = df[['Temperature', 'Humidity', 'MQ135(CO)', 'MQ135(NH3)']].copy()
print("\nSelected columns:")
print(df_selected.head())

# -----------------------------
# Step 3: Create 'Condition' column based on MQ135
# -----------------------------
# Threshold example: MQ135 > 400 -> Spoiled, else Fresh
def label_condition(mq_value):
    if mq_value > 40:
        return 'Spoiled'
    else:
        return 'Fresh'

df_selected['Condition'] = df_selected['MQ135(NH3)'].apply(label_condition)

print("\nDataset with Condition column:")
print(df_selected.head(10))

# -----------------------------
# Step 4: Save the updated dataset
# -----------------------------
df_selected.to_csv("dataset_with_condition.csv", index=False)
print("\n✅ Condition column created and dataset saved as 'dataset_with_condition.csv'")

