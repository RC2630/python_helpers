import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import OneHotEncoder
from collections.abc import Iterable
from typing import cast, NamedTuple, Any
from sklearn.metrics import accuracy_score
from numpy.typing import NDArray
import re

class DecisionTree(NamedTuple):

    data: pd.DataFrame
    features: list[str]
    target: str
    features_to_values: dict[str, set[str]]
    transformed_features: pd.DataFrame
    encoder: OneHotEncoder
    model: DecisionTreeClassifier
    classes: list[str]
    tree: str

    def __repr__(self) -> str:
        return self.tree

    @property
    def pred_target(self) -> NDArray[Any]:
        return self.model.predict(self.transformed_features)

    @property
    def accuracy_score(self) -> float:
        return float(accuracy_score(self.data[self.target], self.pred_target))

    @property
    def accuracy_fraction(self) -> str:
        correct: int = (self.data[self.target] == self.pred_target).sum()
        return f"{correct}/{len(self.data)}"

    @property
    def data_with_pred_target(self) -> pd.DataFrame:
        return self.data.assign(**{
            f"{self.target}_pred": self.pred_target,
            "is_correct": self.pred_target == self.data[self.target]
        })

    @property
    def data_only_features_and_target(self) -> pd.DataFrame:
        return self.data_with_pred_target[[*self.features, self.target, f"{self.target}_pred", "is_correct"]]

    @property
    def errors(self) -> pd.DataFrame:
        return self.data_with_pred_target[self.data[self.target] != self.pred_target].iloc[:, :-1]

    @property
    def errors_only_features_and_target(self) -> pd.DataFrame:
        return self.data_only_features_and_target[self.data[self.target] != self.pred_target].iloc[:, :-1]

# ---------------------------------------------------

def get_decision_tree(
    data: pd.DataFrame, features: Iterable[str], target: str, show_accuracy: bool = True
) -> DecisionTree:
    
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
    classes: list[str] = list(map(str, model.classes_))

    tree: str = export_text(
        model,
        feature_names = list(X.columns),
        class_names = classes,
        max_depth = model.get_depth(),
        show_weights = show_accuracy
    )

    for feature, values in feature_to_values.items():
        for value in values:
            tree = tree.replace(f"{feature}_{value} >  0.50", f"{feature} = {value}")
            if len(values) == 2:
                other_value: str = next(val for val in values if val != value)
                tree = tree.replace(f"{feature}_{value} <= 0.50", f"{feature} = {other_value}")
            else:
                tree = tree.replace(f"{feature}_{value} <= 0.50", f"{feature} != {value}")

    def weights_to_accuracy(matched: re.Match[str]) -> str:
        weights: list[int] = [int(float(weight)) for weight in matched.group(1).split(", ")]
        pred_class: str = matched.group(3)
        pred_class_index: int = classes.index(pred_class)
        correct: int = weights[pred_class_index]
        fraction: str = f"{correct}/{sum(weights)}"
        return f"{matched.group(2)} ({fraction})\n"

    tree = tree.replace(" class: ", f" {target}: ")
    if show_accuracy:
        tree = re.sub(r"weights: \[([^\]]+)\] ([^\n]+: ([^\n]+))\n", weights_to_accuracy, tree)

    return DecisionTree(data, features, target, feature_to_values, X, encoder, model, classes, tree.strip())