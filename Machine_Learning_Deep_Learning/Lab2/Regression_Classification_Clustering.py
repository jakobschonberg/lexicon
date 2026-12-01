from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.neighbors import KNeighborsClassifier
import matplotlib.pyplot as plt
import numpy as np
DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

#1
x = pd.get_dummies(apartments, columns=['district'], dtype=int)
x = x.drop(columns='price_kr')
y = apartments.price_kr
print(x.shape, y.shape)

#2
print("\n#2")
x_train, x_test, y_train, y_test = train_test_split(np.array(x), y, test_size=0.2, random_state=42)
print(y_train.shape, y_test.shape)

#3
print("\n#3")
model = LinearRegression()
model.fit(np.array(x), y)
print(round(model.score(x_test, y_test),3))

#4
print("\n#4")
df_coef = pd.DataFrame(x.columns, np.rint(model.coef_).astype(int))
print(df_coef)

#5
print("\n#5")
x_predict = pd.DataFrame({"area_m2": [65],
                          "rooms": [3],
                          "floor": [2],
                          "year_built": [1995],
                          "distance_center_km": [1.8],
                          "balcony": [1],
                          "monthly_fee_kr": [3500],
                          "district_Centrum": [0],
                          "district_Eriksberg": [0],
                          "district_Gottsunda": [0],
                          "district_Luthagen": [1],
                          "district_Sävja": [0]
                        })
print(np.rint(model.predict(x_predict)).astype(int))

#6
print("\n#6")
print(churn.churned.value_counts())

#7
print("\n#7")
x = churn
x = x.drop(columns=['customer_id', 'churned'])
y = churn.churned
x_train, x_test, y_train, y_test = train_test_split(np.array(x), y, test_size=0.2, random_state=42, stratify=y)
model = LogisticRegression(max_iter=1000)
model.fit(np.array(x_train), y_train)
print(round(model.score(x_test, y_test),3))

#8
print("\n#8")
print(model.predict_proba(x_test[:5]))

#9
print("\n#9")
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(np.array(x_train), y_train)
print(round(model.score(x_test, y_test),3))

#10
print("\n#10")
print(export_text(model, feature_names=list(x.columns)))

#11
print("\n#11")
scaler = StandardScaler()
x = x.drop(columns=['months_as_customer', 'days_since_last_order', 'newsletter', 'support_tickets'])
print(x.columns)
x_scaled = scaler.fit_transform(x)
model = KMeans(n_clusters=3, n_init=10, random_state=42)
y_kmeans = model.fit(x_scaled)
#print(x_scaled[:1,0])
churn['group'] = model.labels_
print('orders_last_year\n')
print(churn.groupby('group')['orders_last_year'].describe())
print('avg_order_value\n')
print(churn.groupby('group')['avg_order_value'].describe())

plt.scatter(data=churn.where(churn['group'] == 0), x='orders_last_year', y='avg_order_value', c='red', label='Group 1')
plt.scatter(data=churn.where(churn['group'] == 1), x='orders_last_year', y='avg_order_value', c='blue', label='Group 2')
plt.scatter(data=churn.where(churn['group'] == 2), x='orders_last_year', y='avg_order_value', c='green', label='Group 3')
plt.title('Clusters of Orders')
plt.xlabel('Orders Last Year')
plt.ylabel('Average Order Value')
plt.legend()
plt.show()
'''
Group 1 is low number of orders
Group 2 is high number of orders
Group 3 is high average order value
'''

#12
print("\n#12")
x = churn
x = x.drop(columns=['customer_id', 'churned'])
model = KNeighborsClassifier(n_neighbors=1)
model.fit(np.array(x_train), y_train)
print("k=1:",round(model.score(x_test, y_test),3))
model = KNeighborsClassifier(n_neighbors=5)
model.fit(np.array(x_train), y_train)
print("k=5:",round(model.score(x_test, y_test),3))
model = KNeighborsClassifier(n_neighbors=15)
model.fit(np.array(x_train), y_train)
print("k=15:",round(model.score(x_test, y_test),3))
