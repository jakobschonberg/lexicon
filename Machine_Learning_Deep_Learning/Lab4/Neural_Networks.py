from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, r2_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, FunctionTransformer
import numpy as np
DATA = Path(__file__).parent
digits = load_digits()             # built into scikit-learn, no file needed
churn = pd.read_csv(DATA / "churn.csv")
apartments = pd.read_csv(DATA / "apartments.csv")


#1
print("#1")
print(digits.data.shape)
print(digits.target[:10])
plt.imshow(digits.images[0], cmap="Greys")
plt.show()

#2
print("\n#2")
model = LogisticRegression(max_iter=5000)
x = digits.data
y = digits.target
x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=y)
model.fit(x_train, y_train)
#print(classification_report(y_pred=model.predict(x_test), y_true=y_test))
#print(confusion_matrix(y_pred=model.predict(x_test), y_true=y_test))
print(round(accuracy_score(y_pred=model.predict(x_test), y_true=y_test), 3))
'''
100 iterations would have been enough as it failed to converge after that.
'''

#3
print("\n#3")
def mlpc(networksize, print_conf):
    model = MLPClassifier(hidden_layer_sizes=networksize, max_iter=1000, random_state=42)
    x_train, x_test, y_train, y_test = train_test_split(x/16, y, test_size=0.2, random_state=42, stratify=y)
    model.fit(x_train, y_train)
    print(round(accuracy_score(y_pred=model.predict(x_test), y_true=y_test), 3))

    #4
    if(print_conf):
        print("\n#4")
        print(confusion_matrix(y_pred=model.predict(x_test), y_true=y_test))
        '''
        0 <-> 4 : 1
        1 <-> 8 : 4
        6 <-> 8 : 1
        '''

#3 (cont)
mlpc((50,), True)


#5
print("\n#5")
mlpc((5,), False)
mlpc((20,), False)
mlpc((100,), False)
mlpc((100,50), False)
#bigger network is not always better

#6
model = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
x_train, x_test, y_train, y_test = train_test_split(x/16, y, test_size=0.2, random_state=42, stratify=y)
model.fit(x_train, y_train)
fig, ax = plt.subplots(figsize=(8,5))
plt.plot(model.loss_curve_)
ax.set_title('MLPClassifier convergence')
ax.set_xlabel('epoch (iterations)')
ax.set_ylabel('loss')
plt.show()

#7
print("\n#7")
found = False
i = 0
y_pred = model.predict(x_test)
wrong_pred_indexes = [i for i in range(len(y_test)) if y_test[i] != y_pred[i]]
if (len(wrong_pred_indexes)):
    plt.imshow(digits.images[wrong_pred_indexes[0]], cmap="Greys")
    plt.show()
    print("Digit is:", y_test[wrong_pred_indexes[0]],
        "but model predicted:", y_pred[wrong_pred_indexes[0]])
# what do you mean that's a 6?, looks like a 0 to me

#8
print("\n#8")
yc = churn.churned
xc = churn.drop(columns=['churned', 'customer_id'])
xc_train, xc_test, yc_train, yc_test = train_test_split(np.array(xc), yc, test_size=0.2, random_state=42, stratify=yc)
model = MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
model.fit(np.array(xc_train), yc_train)
print(classification_report(y_pred=model.predict(xc_test), y_true=yc_test))
print(confusion_matrix(y_pred=model.predict(xc_test), y_true=yc_test))

model = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42))
model.fit(np.array(xc_train), yc_train)
print(classification_report(y_pred=model.predict(xc_test), y_true=yc_test))
print(confusion_matrix(y_pred=model.predict(xc_test), y_true=yc_test))

'''
Same accuracy 0.850 (both got 30 out of 200 tests wrong).
Recall changes from 0.12 to 0.24 with scaling.
'''

#9
'''
The Logistic regression performed very slightly better 0.86 accuracy / 0.27 recall
than the neural network 0.85 accuracy / 0.24
The Logistic regression is also simpler (less resource heavy to train)

Also with a 0.3 threshold we were able to "improve" the Logistic regression to 0.86 accuracy / 0.52 recall
'''

#10
print("\n#10")
df = pd.get_dummies(apartments, columns=['district'])
x = df.drop(columns=['price_kr'])
y = apartments.price_kr
transformer = FunctionTransformer(np.invert)
y = transformer.transform(y)
x_train, x_test, y_train, y_test = train_test_split(np.array(x), y, test_size=0.2, random_state=42)
model = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(100,100), max_iter=5000, random_state=42))
model.fit(np.array(x_train), y_train)
print(round(r2_score(y_pred=model.predict(x_test), y_true=y_test), 3))

model = LinearRegression()
model.fit(np.array(x_train), y_train)
print(round(r2_score(y_pred=model.predict(x_test), y_true=y_test), 3))

#Linear regression has better r2_score