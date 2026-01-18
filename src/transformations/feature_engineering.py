import pandas as pd
import numpy as np

from typing import List, Optional, Dict, Tuple
from sklearn.preprocessing import (
    StandardScaler,
    MinMaxScaler,
    RobustScaler,
    OneHotEncoder,
    LabelEncoder,
    PolynomialFeatures,
    KBinsDiscretizer,
)
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.decomposition import PCA
from scipy import stats


# =================================================
# Feature Engineer
# =================================================
class FeatureEngineer:
    """
    Comprehensive, stateful feature engineering utility.
    """

    def __init__(self):
        self.scalers: Dict[str, object] = {}
        self.encoders: Dict[str, object] = {}
        self.selectors: Dict[str, SelectKBest] = {}
        self.pcas: Dict[str, PCA] = {}

    # -------------------------------------------------
    # Missing Values
    # -------------------------------------------------
    def handle_missing_values(
        self,
        df: pd.DataFrame,
        strategy: str = "mean",
        fill_value: Optional[float] = None,
    ) -> pd.DataFrame:
        df = df.copy()

        if strategy == "drop":
            return df.dropna()

        for col in df.columns:
            if df[col].isna().any():
                if strategy == "mean" and pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].mean())
                elif strategy == "median" and pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].median())
                elif strategy == "mode":
                    df[col] = df[col].fillna(df[col].mode()[0])
                elif strategy == "fill":
                    if fill_value is None:
                        raise ValueError("fill_value must be provided for 'fill' strategy")
                    df[col] = df[col].fillna(fill_value)

        return df

    # -------------------------------------------------
    # Categorical Encoding
    # -------------------------------------------------
    def encode_categorical_features(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "onehot",
    ) -> pd.DataFrame:
        df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=["object", "category"]).columns.tolist()

        for col in columns:
            if method == "onehot":
                encoder_key = f"ohe_{col}"

                if encoder_key not in self.encoders:
                    encoder = OneHotEncoder(
                        sparse=False,
                        handle_unknown="ignore",
                        drop="first",
                    )
                    encoded = encoder.fit_transform(df[[col]])
                    self.encoders[encoder_key] = encoder
                else:
                    encoder = self.encoders[encoder_key]
                    encoded = encoder.transform(df[[col]])

                feature_names = encoder.get_feature_names_out([col])
                encoded_df = pd.DataFrame(encoded, columns=feature_names, index=df.index)

                df = pd.concat([df.drop(columns=[col]), encoded_df], axis=1)

            elif method == "label":
                encoder_key = f"label_{col}"

                if encoder_key not in self.encoders:
                    encoder = LabelEncoder()
                    df[col] = encoder.fit_transform(df[col].astype(str))
                    self.encoders[encoder_key] = encoder
                else:
                    df[col] = self.encoders[encoder_key].transform(df[col].astype(str))

        return df

    # -------------------------------------------------
    # Scaling
    # -------------------------------------------------
    def scale_features(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "standard",
    ) -> pd.DataFrame:
        df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()

        scaler_map = {
            "standard": StandardScaler,
            "minmax": MinMaxScaler,
            "robust": RobustScaler,
        }

        scaler_key = f"scaler_{method}"

        if scaler_key not in self.scalers:
            scaler = scaler_map[method]()
            df[columns] = scaler.fit_transform(df[columns])
            self.scalers[scaler_key] = scaler
        else:
            df[columns] = self.scalers[scaler_key].transform(df[columns])

        return df

    # -------------------------------------------------
    # Polynomial Features
    # -------------------------------------------------
    def create_polynomial_features(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        degree: int = 2,
    ) -> pd.DataFrame:
        df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()

        key = f"poly_{degree}"

        if key not in self.encoders:
            poly = PolynomialFeatures(degree=degree, include_bias=False)
            features = poly.fit_transform(df[columns])
            self.encoders[key] = poly
        else:
            poly = self.encoders[key]
            features = poly.transform(df[columns])

        names = poly.get_feature_names_out(columns)
        poly_df = pd.DataFrame(features, columns=names, index=df.index)

        return pd.concat([df.drop(columns=columns), poly_df], axis=1)

    # -------------------------------------------------
    # Feature Selection
    # -------------------------------------------------
    def select_features(
        self,
        df: pd.DataFrame,
        target: pd.Series,
        k: int = 10,
        method: str = "f_classif",
    ) -> pd.DataFrame:
        key = f"{method}_{k}"

        score_func = f_classif if method == "f_classif" else mutual_info_classif

        if key not in self.selectors:
            selector = SelectKBest(score_func=score_func, k=k)
            selector.fit(df, target)
            self.selectors[key] = selector
        else:
            selector = self.selectors[key]

        selected = selector.transform(df)
        cols = df.columns[selector.get_support()]

        return pd.DataFrame(selected, columns=cols, index=df.index)

    # -------------------------------------------------
    # PCA
    # -------------------------------------------------
    def apply_pca(
        self,
        df: pd.DataFrame,
        n_components: Optional[int] = None,
        variance_threshold: float = 0.95,
    ) -> pd.DataFrame:
        key = f"pca_{n_components}_{variance_threshold}"

        if key not in self.pcas:
            if n_components is None:
                temp_pca = PCA()
                temp_pca.fit(df)
                n_components = np.argmax(
                    np.cumsum(temp_pca.explained_variance_ratio_) >= variance_threshold
                ) + 1

            pca = PCA(n_components=n_components)
            transformed = pca.fit_transform(df)
            self.pcas[key] = pca
        else:
            pca = self.pcas[key]
            transformed = pca.transform(df)

        return pd.DataFrame(
            transformed,
            columns=[f"PC{i+1}" for i in range(transformed.shape[1])],
            index=df.index,
        )

    # -------------------------------------------------
    # Outliers
    # -------------------------------------------------
    def detect_outliers(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "iqr",
        threshold: float = 1.5,
    ) -> pd.DataFrame:
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()

        outliers = pd.DataFrame(False, index=df.index, columns=columns)

        for col in columns:
            if method == "iqr":
                q1, q3 = df[col].quantile([0.25, 0.75])
                iqr = q3 - q1
                outliers[col] = (df[col] < q1 - threshold * iqr) | (
                    df[col] > q3 + threshold * iqr
                )
            elif method == "zscore":
                outliers[col] = np.abs(stats.zscore(df[col])) > threshold

        return outliers

    def remove_outliers(self, df: pd.DataFrame, **kwargs) -> pd.DataFrame:
        mask = self.detect_outliers(df, **kwargs).any(axis=1)
        return df.loc[~mask]

    # -------------------------------------------------
    # Pipeline
    # -------------------------------------------------
    def pipeline_transform(
        self,
        df: pd.DataFrame,
        target: Optional[pd.Series] = None,
        steps: Optional[List[Tuple[str, Dict]]] = None,
    ) -> pd.DataFrame:
        if steps is None:
            steps = [
                ("missing", {"strategy": "mean"}),
                ("encode", {"method": "onehot"}),
                ("scale", {"method": "standard"}),
            ]

        X = df.copy()

        for name, params in steps:
            if name == "missing":
                X = self.handle_missing_values(X, **params)
            elif name == "encode":
                X = self.encode_categorical_features(X, **params)
            elif name == "scale":
                X = self.scale_features(X, **params)
            elif name == "poly":
                X = self.create_polynomial_features(X, **params)
            elif name == "select" and target is not None:
                X = self.select_features(X, target, **params)
            elif name == "pca":
                X = self.apply_pca(X, **params)
            elif name == "outliers":
                X = self.remove_outliers(X, **params)

        return X
