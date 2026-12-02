from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, FixedThresholdClassifier, cross_val_score
from sklearn.dummy import DummyRegressor, DummyClassifier
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score, zero_one_loss, confusion_matrix, classification_report
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

#1
print("#1")

#apartments
df = pd.get_dummies(apartments, columns=['district'])
x = df.drop(columns=['price_kr'])
y = apartments.price_kr
x_train, x_test, y_train, y_test = train_test_split(np.array(x), y, test_size=0.2, random_state=42)

model = DummyRegressor()
model.fit(np.array(x_train), y_train)
print(int(mean_absolute_error(y_pred=model.predict(x_test), y_true=y_test)))

#churn
yc = churn.churned
xc = churn.drop(columns=['churned', 'customer_id'])
xc_train, xc_test, yc_train, yc_test = train_test_split(np.array(xc), yc, test_size=0.2, random_state=42, stratify=yc)

#2
print("\n#2")
model = LinearRegression()
model.fit(np.array(x_train), y_train)
print(int(mean_absolute_error(y_pred=model.predict(x_test), y_true=y_test)))
#Mean absoulte error of this model is about 25% of the dummy model.
print(int(root_mean_squared_error(y_pred=model.predict(x_test), y_true=y_test)))
print(round(r2_score(y_pred=model.predict(x_test), y_true=y_test),3))

#3
'''
If you draw a straight line in a graph representing our model.
The mean absoulte error is the mean distance that dots on that graph is from the line is the mean absolute error.
'''

#4
print("\n#4")
model = DummyClassifier(strategy="most_frequent")
model.fit(np.array(xc), yc)
print(1 - round(zero_one_loss(y_pred=model.predict(xc_test), y_true=yc_test), 3))
print(model.predict(xc_test)) #Same prediction for every input

#5
print("\n#5")
model = LogisticRegression(max_iter=1000)
model.fit(np.array(xc), yc)
conf_matrix = confusion_matrix(y_pred=model.predict(xc_test), y_true=yc_test)
print(conf_matrix)
tn, fp, fn, tp = conf_matrix.ravel().tolist()
print(f"tn: {tn}  fp: {fp}  fn: {fn}  tp: {tp}")

#6
print("\n#6")
print(classification_report(y_pred=model.predict(xc_test), y_true=yc_test))
'''
tp = true positives
fp = false positives
fn = false negatives
The precision is the ratio tp / (tp + fp)  (percent of predicted postives were correct, says nothing about false negatives)
The recall is the ratio tp / (tp + fn)   (perecent of positives identified correctly, says nothing about false postives)
'''
'''
Churned = 1 represents leaving. Recall for churned = 1 is 0.27, meaning the model correctly identified 27% of the customers who actually left.
'''

#7
print("\n#7")
model = FixedThresholdClassifier(estimator=LogisticRegression(max_iter=1000), threshold=0.3)
model.fit(np.array(xc), yc)
print(confusion_matrix(y_pred=model.predict(xc_test), y_true=yc_test))
print(classification_report(y_pred=model.predict(xc_test), y_true=yc_test))
'''
For Churned = 1: Precision decreased from 0.69 to 0.61, while recall increased from 0.27 to 0.52
Overall: It went from 0.855 accuracy to 0.860 accuracy (It got 1 more value correct total)
'''

#8
print("\n#8")
def DTR(x_train, y_train, x_test, y_test, print_all_depths):
    best_r2 = -1
    best_depth = -1
    for d in range(1,16):
        model = DecisionTreeRegressor(max_depth=d, random_state=42)
        model.fit(np.array(x_train), y_train)
        score = r2_score(y_pred=model.predict(x_test), y_true=y_test)
        if print_all_depths:
            print(f'{d:<2}', round(score,10))
        if (score > best_r2):
            best_r2 = score
            best_depth = d
    print(f'Best depth: {best_depth}  R² = {round(best_r2, 4)}')

DTR(x_train, y_train, x_test, y_test, True)
# Best depth: 5  R² = 0.8396

DTR(x_test, y_test, x_test, y_test, True) ## training on test data = no good
# Best depth: 10-15  R² = 1.0000 (perfect score on depth 10+)

#9
print("\n#9")
'''
The model was trained on the same data that we evaluated at.
A perfect score might mean that it's "overfitted" and in fact we could easily
test it using the x_train, y_train as test-data instead to varify if it's a good model or not.
The problem with overfitting is that we are creating a model that fits the data rather than a model that fits reality.
'''
DTR(x_test, y_test, x_train, y_train, False)
#just to verify not only is this model not best on 10+ depth it's also pretty bad at its best depth

#10
print("\n#10")
scores = cross_val_score(LinearRegression(), np.array(x), y, cv=5)
print("mean:", scores.mean().round(3), " std:", scores.std().round(4))
'''
With cross-validation, instead of splitting the data into one training part and one testing part,
we split it into several parts and then train the model on different combinations of the data as training part and testing part.
Thus we use all data as training data and all data as testing data while avoiding validating the model on the test data.
That is, at no point during the evaluation part of fitting the model, does it score itself on the same data it just trained on.

Since more data was used for training/testing we expect the resulting model to be better than a fixed split between train and test data.
'''

#11
'''
a - Could be OK (a bit safer if we make it a Date not an exact DateTime, but still questionable, why do we need it?)
b - Leak (especially bad if it's a small city) 
c - OK
d - Leak (depends what you mean by payment method, if you mean payment details then that's for sure a Leak, if you just mean payment type then maybe it could be ok)
'''

#12
print("\n#12")
best_f1 = -1
best_depth = -1
for d in range(2, 9):
    scores = cross_val_score(DecisionTreeClassifier(max_depth=d), np.array(xc_train), yc_train, scoring="f1", cv=5)
    score = scores.mean()
    print(d, score.round(3))
    if (score > best_f1):
        best_f1 = score
        best_depth = d
print(f'Best depth: {best_depth}  F1 = {round(best_f1, 4)}')