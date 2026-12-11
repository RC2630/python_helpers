import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import OneHotEncoder
from collections.abc import Iterable
from typing import cast, NamedTuple

class DecisionTree(NamedTuple):

    data: pd.DataFrame
    features: list[str]
    target: str
    features_to_values: dict[str, set[str]]
    transformed_features: pd.DataFrame
    encoder: OneHotEncoder
    model: DecisionTreeClassifier
    tree: str

    def __repr__(self) -> str:
        return self.tree

# ---------------------------------------------------

def get_decision_tree(data: pd.DataFrame, features: Iterable[str], target: str) -> DecisionTree:
    features = list(features)
    feature_to_values: dict[str, set[str]] = {}
    for feature in features:
        feature_to_values[feature] = {str(value) for value in data[feature]}
    X: pd.DataFrame = data[features]
    encoder = OneHotEncoder(drop = "if_binary", sparse_output = False)
    encoder.set_output(transform = "pandas")
    X = cast(pd.DataFrame, encoder.fit_transform(X))
    model = DecisionTreeClassifier(random_state = 0)
    model.fit(X, data[target])
    tree: str = export_text(
        model,
        feature_names = list(X.columns),
        class_names = list(map(str, model.classes_)),
        max_depth = model.get_depth()
    )
    for feature, values in feature_to_values.items():
        for value in values:
            tree = tree.replace(f"{feature}_{value} >  0.50", f"{feature} = {value}")
            if len(values) == 2:
                other_value: str = next(val for val in values if val != value)
                tree = tree.replace(f"{feature}_{value} <= 0.50", f"{feature} = {other_value}")
            else:
                tree = tree.replace(f"{feature}_{value} <= 0.50", f"{feature} != {value}")
    tree = tree.replace(" class: ", f" {target}: ").strip()
    return DecisionTree(data, features, target, feature_to_values, X, encoder, model, tree)