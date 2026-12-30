# Load the data
import pandas as pd
flights = pd.read_csv("flights.csv.gz")
airlines = pd.read_csv("airlines.csv")
print(flights.shape)
print(flights.head())

# Inspect before cleaning
print(flights[["dep_time","arr_delay"]].isna().sum())
print("duplicates:", flights.duplicated().sum())

# Clean and create a label
clean = flights.dropna(subset=["dep_delay", "arr_delay"]).copy()
clean["late"] = (clean["arr_delay"] > 15).astype(int)
print(len(clean))
print(round(clean["late"].mean() * 100, 1), "% late")

# Load into a database
import sqlite3
con = sqlite3.connect("airport.db")
clean.to_sql("flights", con, index=False, if_exists="replace")
airlines.to_sql("airlines", con, index=False, if_exists="replace")

# Which airline is late most often?
print(pd.read_sql("""SELECT a.name, COUNT(*) AS flights,
       ROUND(100.0*AVG(f.late),1) AS late_pct
FROM flights f JOIN airlines a ON f.carrier = a.carrier
GROUP BY a.name HAVING COUNT(*) >= 1000
ORDER BY late_pct DESC LIMIT 5""", con))

# Does the time of day matter?
print(pd.read_sql("""SELECT hour, ROUND(100.0*AVG(late),1) AS late_pct
FROM flights GROUP BY hour ORDER BY hour""", con))

# Which months are worst?
print(pd.read_sql("""SELECT month, ROUND(100.0*AVG(late),1) AS late_pct
FROM flights GROUP BY month ORDER BY late_pct DESC""", con))
