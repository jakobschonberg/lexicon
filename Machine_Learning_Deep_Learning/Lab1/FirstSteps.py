from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn
import numpy as np
DATA = Path(__file__).parent          # the folder this .py file is in
df = pd.read_csv(DATA / "apartments.csv")

#1
print("#1")
print(sklearn.__version__, pd.__version__)

#2
print("\n#2")
print(df.head())
print(df.shape)

#3
print("\n#3")
print(df.describe().round(0))

#4
print("\n#4")
print(df.groupby('district').price_kr.mean().sort_values(ascending=False).round(0))

#5
'''
label/y is 'price_kr'
3 columns we could use for features/x:
* area_m2
* year_built
* distance_center_km
This is regression. We are trying to predict a price.
'''

#6
'''
a - supervised regression
b - unsupervised
c - supervised classification
d - supervised regression
e - supervised classification
f - unsupervised
'''

#7
fig, ax = plt.subplots(figsize=(8,5))
sns.scatterplot(data=df, x='area_m2', y='price_kr', ax=ax)
ax.set_title('Price increases with area')
ax.set_xlabel('Area (m²)')
ax.set_ylabel('Price (SEK)')
plt.show()

#8
print("\n#8")
model = sklearn.linear_model.LinearRegression()
# For now we train on all data instead of splitting it up on train and test data.
# If we wanted to split we could have done something like:
# X_train, X_test, y_train, y_test = sklearn.model_selection.train_test_split(
#     pd.DataFrame(df.area_m2), df.price_kr, random_state=0)
model.fit(np.array(pd.DataFrame(df.area_m2)), df.price_kr)
print("Coefficients: \n", np.rint(model.coef_).astype(int))
print("Intercept: \n", np.rint(model.intercept_).astype(int))

#9
print("\n#9")
print(np.rint(model.predict(pd.DataFrame([70]))).astype(int))

#10
print("\n#10")
print(np.rint(model.predict(pd.DataFrame([30, 70, 120]))).astype(int))
#Coef is about 38k, diff from 30 to 70 is 40, from 70 to 120 is 50...
#so we expect price to go up about 38k*40 = 1.520.000 and then 38k*50 = 1.900.000
#Looks about right

#11
print("\n#11")
model2 = sklearn.linear_model.LinearRegression()
features = pd.DataFrame.transpose(pd.DataFrame([df.area_m2, df.distance_center_km]))
model2.fit(np.array(features), df.price_kr)
result = np.rint(model2.predict(pd.DataFrame([[70, 1],[70, 8]]))).astype(int)
print(result)
print("Differance: ", result[0] - result[1])