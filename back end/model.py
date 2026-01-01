from sklearn.tree import DecisionTreeClassifier
import numpy as np

X = np.array([
    [0.40, 1],
    [0.65, 2],
    [0.30, 3],
    [0.80, 1]
])

y = ["Silent", "Missense", "Nonsense", "Silent"]

model = DecisionTreeClassifier()
model.fit(X, y)

def predict_mutation(gc_content, codon_position):
    return model.predict([[gc_content, codon_position]])[0]
