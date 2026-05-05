import pandas as pd
import matplotlib.pyplot as plt

# Load the data
df = pd.read_csv("results/results.csv")

# Clean column names (removes accidental spaces)
df.columns = df.columns.str.strip()

# Plotting the lines
plt.plot(df["Records"], df["MySQL_Time"], marker='o', label='MySQL')
plt.plot(df["Records"], df["Mongo_Time"], marker='o', label='MongoDB')

plt.xlabel("Number of Records")
plt.ylabel("Execution Time (seconds)")
plt.title("Database Performance Comparison")
plt.legend()
plt.grid(True)

plt.savefig("results/performance_graph.png")
print("Graph saved to results/performance_graph.png")