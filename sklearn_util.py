import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import OneHotEncoder
from collections.abc import Iterable
from typing import cast

def get_decision_tree_binary_features(data: pd.DataFrame, features: Iterable[str], target: str) -> str:
    "all features must be binary (i.e. have only 2 possible values)"
    features = list(features)
    feature_to_values: dict[str, set[str]] = {}
    for feature in features:
        feature_to_values[feature] = {str(value) for value in data[feature]}
    assert all(len(values) == 2 for values in feature_to_values.values())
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
            other_value: str = next(val for val in values if val != value)
            tree = tree.replace(f"{feature}_{value} <= 0.50", f"{feature} = {other_value}")
            tree = tree.replace(f"{feature}_{value} >  0.50", f"{feature} = {value}")
    tree = tree.replace(" class: ", f" {target}: ")
    return tree