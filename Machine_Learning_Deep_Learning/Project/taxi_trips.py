from pathlib import Path as PathLibPath
import pandas as pd
taxi_raw = pd.read_csv("taxi_trips.csv", parse_dates=['pickup','dropoff'])
taxi = taxi_raw.copy()
print(taxi.shape)
print(taxi.info())


