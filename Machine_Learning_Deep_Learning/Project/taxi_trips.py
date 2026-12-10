from pathlib import Path as PathLibPath
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.tree import DecisionTreeRegressor, export_text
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
beta_model = LinearRegression()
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
lin_model = LinearRegression()
lin_model.fit(x_train, y_train)
print('Linear R2/RSME score:')
print(round(r2_score(y_pred=lin_model.predict(x_test), y_true=y_test), 4))
print(round(root_mean_squared_error(y_pred=lin_model.predict(x_test), y_true=y_test), 4))

#6
print('\n#6')
tree_model = DecisionTreeRegressor(max_depth=5, random_state=42)
tree_model.fit(x_train, y_train)
print('Decision Tree R2/RSME score:')
print(round(r2_score(y_pred=tree_model.predict(x_test), y_true=y_test), 4))
print(round(root_mean_squared_error(y_pred=tree_model.predict(x_test), y_true=y_test), 4))

cluster_model = KNeighborsRegressor(n_neighbors=85)
cluster_model.fit(x_train, y_train)
print('\nK-neighbors R2/RSME score:')
print(round(r2_score(y_pred=cluster_model.predict(x_test), y_true=y_test), 4))
print(round(root_mean_squared_error(y_pred=cluster_model.predict(x_test), y_true=y_test), 4))

a = 112
b = 34
# besta = -1
# bestb = -1
# bestr2 = -1000
print('\nNeural Network R2/RSME score:')
# for i in range (0, 100):
nn_model = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(a,b), max_iter=5000, random_state=42))
nn_model.fit(np.array(x_train), y_train)
r2 = r2_score(y_pred=nn_model.predict(x_test), y_true=y_test)
print(round(r2,4))
print(round(root_mean_squared_error(y_pred=nn_model.predict(x_test), y_true=y_test), 4))
#     # if r2 > bestr2:
#     #     bestr2 = r2
#     #     besta = a
#     #     bestb = b
#         print(f'a: {besta}\nb: {bestb}\nr2: {bestr2}')
#     a = randint(max(1, besta - 3),besta + 3)
#     b = randint(max(1, bestb - 3),bestb + 3)
# print("done")

#7
print('\n#7')
#let's try training on test data and test on train data (20/80) instead of (80/20), but a quick check

lin_model2 = LinearRegression()
lin_model2.fit(x_test, y_test)
print('Linear R2/RSME score on test data:')
print(round(r2_score(y_pred=lin_model2.predict(x_train), y_true=y_train), 4))
print(round(root_mean_squared_error(y_pred=lin_model2.predict(x_train), y_true=y_train), 4))

tree_model2 = DecisionTreeRegressor(max_depth=5, random_state=42)
tree_model2.fit(x_test, y_test)
print('\nDecision Tree R2/RSME score on test data:')
print(round(r2_score(y_pred=tree_model2.predict(x_train), y_true=y_train), 4))
print(round(root_mean_squared_error(y_pred=tree_model2.predict(x_train), y_true=y_train), 4))

cluster_model2 = KNeighborsRegressor(n_neighbors=85)
cluster_model2.fit(x_test, y_test)
print('\nK-neighbors R2/RSME score on test data:')
print(round(r2_score(y_pred=cluster_model2.predict(x_train), y_true=y_train), 4))
print(round(root_mean_squared_error(y_pred=cluster_model2.predict(x_train), y_true=y_train), 4))

print('\nNeural Network R2/RSME score on test data:')
nn_model2 = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(112,34), max_iter=5000, random_state=42))
nn_model2.fit(x_test, y_test)
print(round(r2_score(y_pred=nn_model2.predict(x_train), y_true=y_train),4))
print(round(root_mean_squared_error(y_pred=nn_model2.predict(x_train), y_true=y_train), 4))

'''
#3 out of 4 models performed slightly worse when we flipped the test data with the training data.
Which is kind of expected for those 3 since it has less data to train on.
But... the DecisionTreeTregressor actually got a better scores (and also now better scores than Linear model)

The one model that lost the most scores was the Neural Network, so it might have been slightly overfitted.

The one certain conclusion we can make is that the 2 best models (at least with the parameters we gave them) are linear regression and Decision Tree regression.

Let's see if we can crossfit the data on those two models to get a decision on which model we like better.
'''

linear_scores = cross_val_score(LinearRegression(), np.array(x), y, cv=5)
print("Linear mean:", linear_scores.mean().round(3), " std:", linear_scores.std().round(4))

tree_scores = cross_val_score(DecisionTreeRegressor(max_depth=5, random_state=42), np.array(x), y, cv=5)
print("Decision Tree mean:", tree_scores.mean().round(3), " std:", tree_scores.std().round(4))

'''
Linear mean: 0.946  std: 0.0105
Decision Tree mean: 0.929  std: 0.0374

We conclude that LinearRegression model seems to be the best.
'''

#8
print('\n#8')
lin_model_coef = pd.DataFrame(lin_model.coef_, x.columns, columns=['Coefficients']).sort_values(by='Coefficients', ascending=False)
print(lin_model_coef.head(10))

'''
Out of 410 columns, 6 columns have higher coefficients than distance. Which is unexpected and likely those are overfitted.
Let's see how a model does if it only trains on distance, color, passengers, tolls, pickup_time, weekday and color
'''

x2 = pd.get_dummies(taxi, columns=['color'], dtype=int)
x2 = x2.drop(columns=['total_without_tip', 'fare', 'trip_seconds', 'date', 'pickup_day', 'pickup_hour', 'average_speed', 'dropoff_zone', 'pickup_borough', 'dropoff_borough', 'pickup_zone'])
print(x2.shape, y.shape)
print(x2.head())
x2_train, x2_test, y2_train, y2_test = train_test_split(np.array(x2), y, test_size=0.2, random_state=42)
lin_model3 = LinearRegression()
lin_model3.fit(x2_train, y2_train)
print('Simpler Linear R2/RSME score:')
print(round(r2_score(y_pred=lin_model3.predict(x2_test), y_true=y2_test), 4))
print(round(root_mean_squared_error(y_pred=lin_model3.predict(x2_test), y_true=y2_test), 4))

linear3_scores = cross_val_score(LinearRegression(), np.array(x2), y, cv=5)
print("Simpler Linear mean:", linear3_scores.mean().round(3), " std:", linear3_scores.std().round(4))
lin_model3_coef = pd.DataFrame(lin_model3.coef_, x2.columns, columns=['Coefficients']).sort_values(by='Coefficients', ascending=False)
print(lin_model3_coef)

'''
The model is performing about the same even though we dropped the 403 out of 410 columns including the top 6 coefficients.
Although nothing in the data clearly indicates including those extra 407 columns (dropoff and pickup locations). Common sense tells us that
having those locations doesn't improve our model when all we really need are distance, color (cab company) and tolls.
Passengers weekday and pickup time seems to have very marginal effect and probably when we reality check those columns would just lead to overfitting.
Let's see what happens to our model if we drop those 3:
'''

x3 = x2.drop(columns=['weekday','passengers','pickup_time_s'])
x3_train, x3_test, y3_train, y3_test = train_test_split(np.array(x3), y, test_size=0.2, random_state=42)
lin_model4 = LinearRegression()
lin_model4.fit(x3_train, y3_train)
print('Simpler Linear R2/RSME score:')
print(round(r2_score(y_pred=lin_model4.predict(x3_test), y_true=y3_test), 4))
print(round(root_mean_squared_error(y_pred=lin_model4.predict(x3_test), y_true=y3_test), 4))

linear4_scores = cross_val_score(LinearRegression(), np.array(x3), y, cv=5)
print("Simpler Linear mean:", linear4_scores.mean().round(3), " std:", linear4_scores.std().round(4))
lin_model4_coef = pd.DataFrame(lin_model4.coef_, x3.columns, columns=['Coefficients']).sort_values(by='Coefficients', ascending=False)
print(lin_model4_coef)

#let's do tree again for this x
tree_model4 = DecisionTreeRegressor(max_depth=5, random_state=42)
tree_model4.fit(x3_train, y3_train)
print('Simpler Decision Tree R2/RSME score:')
print(round(r2_score(y_pred=tree_model4.predict(x3_test), y_true=y3_test), 4))
print(round(root_mean_squared_error(y_pred=tree_model4.predict(x3_test), y_true=y3_test), 4))

tree4_scores = cross_val_score(DecisionTreeRegressor(max_depth=5, random_state=42), np.array(x3), y, cv=5)
print("Simpler Decision Tree mean:", tree4_scores.mean().round(3), " std:", tree4_scores.std().round(4))
print(export_text(tree_model4, feature_names=list(x3.columns)))

#Linear regression still better than Decision Tree
'''
distance          2.740873
color_yellow      1.078797
tolls             0.839410
color_green      -1.078797

Now the driving columns make sense. Distance -> Color -> Tolls
'''

#9
print("\nRecommend: Linear Regression")
print("x columns: ", *(x3.columns))
print("y column: total_without_tip")

'''
Model could likely do a bit better for longer trips if we split it into seperate models for short and long trips and trained the long trip model on long trip data
and vice versa.
The short trip data points are more sensitive to error in the data, so we could alternatively discard more short trips before training.

What could go wrong:
Tourist gets into cab and wants a tour ride in a circle including certain destinations (but theey change their mind about destinations mid ride).
Not really a problem for the model, it just needs the total distance, the total tolls and the cab company, but we can't predict correctly if we don't know the route.
Similarily, let's say we predict a route, but there's a traffic jam and route is changed mid-ride.
'''

