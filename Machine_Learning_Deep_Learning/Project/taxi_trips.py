from pathlib import Path as PathLibPath
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn import linear_model
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from random import randint
taxi_raw = pd.read_csv("taxi_clean.csv")
taxi = taxi_raw.copy()
print(taxi.shape)
print(taxi.info())

#3 (cont from ipynb)
# Create beta model to calculate simple y = kx + m for detecting clearly invalid data rows (so we can remove them)
beta_model = linear_model.LinearRegression()
beta_model.fit(np.array(pd.DataFrame(taxi.distance)), taxi.total_without_tip)
coeff = beta_model.coef_[0]
inter = beta_model.intercept_
print("Coefficient: \n", coeff)
print("Intercept: \n", inter)

tot_high_k = 0
tot_norm_k = 0
tot_low_k = 0

for index, row in taxi.iterrows():
    upper_inter = inter + 4 #a lot of short trips seemingly have different intercepts, we add +/- 4 to intercept to give these values the benefit of the doubt
    lower_inter = inter - 4
    lower_k = (row.total_without_tip - lower_inter) / row.distance / coeff
    upper_k = (row.total_without_tip - upper_inter) / row.distance / coeff
    k = (row.total_without_tip - inter) / row.distance / coeff
    if (upper_k > 2):
        tot_high_k += 1
        taxi = taxi.drop(index)
    elif (lower_k < 0.5):
        tot_low_k += 1
        taxi = taxi.drop(index)
    else:
        tot_norm_k += 1
print(f'High k: {tot_high_k} rows removed\nNormal k: {tot_norm_k} rows kept\nLow k: {tot_low_k} rows removed')

taxi['weekday'] = taxi.pickup_day // 7

#4
print('\n#4')

x = pd.get_dummies(taxi, columns=['pickup_zone', 'pickup_borough', 'dropoff_zone', 'dropoff_borough', 'color'], dtype=int)
x = x.drop(columns=['total_without_tip', 'fare', 'trip_seconds', 'date', 'pickup_day', 'pickup_hour', 'average_speed'])
y = taxi.total_without_tip
print(x.shape, y.shape)
x_train, x_test, y_train, y_test = train_test_split(np.array(x), y, test_size=0.2, random_state=42)

#5
print('\n#5')
lin_model = linear_model.LinearRegression()
lin_model.fit(x_train, y_train)
print('Linear R2 score:')
print(round(r2_score(y_pred=lin_model.predict(x_test), y_true=y_test), 4))

#6
print('\n#6')
tree_model = DecisionTreeRegressor(max_depth=5, random_state=42)
tree_model.fit(x_train, y_train)
print('Decision Tree R2 score:')
print(round(r2_score(y_pred=tree_model.predict(x_test), y_true=y_test), 4))

cluster_model = KNeighborsRegressor(n_neighbors=85)
cluster_model.fit(x_train, y_train)
print('\nK-neighbors R2 score:')
print(round(r2_score(y_pred=cluster_model.predict(x_test), y_true=y_test), 4))

a = 112
b = 34
# besta = -1
# bestb = -1
# bestr2 = -1000
print('\nNeural Network R2 score:')
# for i in range (0, 100):
nn_model = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(a,b), max_iter=5000, random_state=42))
nn_model.fit(np.array(x_train), y_train)
r2 = r2_score(y_pred=nn_model.predict(x_test), y_true=y_test)
print(round(r2,4))
#     # if r2 > bestr2:
#     #     bestr2 = r2
#     #     besta = a
#     #     bestb = b
#         print(f'a: {besta}\nb: {bestb}\nr2: {bestr2}')
#     a = randint(max(1, besta - 3),besta + 3)
#     b = randint(max(1, bestb - 3),bestb + 3)
# print("done")

#7
#test each model with crossfitting?