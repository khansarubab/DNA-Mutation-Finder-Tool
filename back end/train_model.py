import joblib
from sklearn.tree import DecisionTreeClassifier

# Features: [GC_content, mutation_count]
X = [
    [30, 0],
    [40, 1],
    [50, 1],
    [60, 2],
    [70, 3],
    [80, 2]
]

# Labels
y = [
    "Silent",
    "Silent",
    "Missense",
    "Missense",
    "Nonsense",
    "Nonsense"
]

model = DecisionTreeClassifier()
model.fit(X, y)

joblib.dump(model, "model.pkl")
print("✅ ML model trained and saved as model.pkl")
