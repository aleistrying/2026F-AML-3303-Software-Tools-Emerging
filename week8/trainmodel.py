"""Week 8 lab: train an Iris classifier and track it with MLflow.

Run locally:   python trainmodel.py
CI runs the same script on every push (see .github/workflows/ml-ci.yml).
"""
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

N_ESTIMATORS = 50
RANDOM_STATE = 42


def train():
    """Train the model, log it to MLflow and return the test accuracy."""
    mlflow.set_experiment("iris_rf_experiment")

    data = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=0.2, random_state=RANDOM_STATE
    )

    with mlflow.start_run():
        model = RandomForestClassifier(n_estimators=N_ESTIMATORS, random_state=RANDOM_STATE)
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)

        mlflow.log_params({"n_estimators": N_ESTIMATORS, "random_state": RANDOM_STATE})
        mlflow.log_metric("accuracy", acc)

        signature = infer_signature(X_train, preds)
        # cloudpickle: newer MLflow defaults to skops, which refuses sklearn trees
        # unless every type is whitelisted. We trained this model ourselves, so
        # plain pickling is fine here.
        mlflow.sklearn.log_model(
            model, name="model", signature=signature, serialization_format="cloudpickle"
        )

        print("Logged accuracy:", acc)
    return acc


if __name__ == "__main__":
    train()
