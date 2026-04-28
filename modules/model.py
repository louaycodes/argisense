import pandas as pd
import numpy as np
import joblib
from xgboost import XGBRegressor
from sklearn.model_selection import cross_val_score

def generate_demo_data(df: pd.DataFrame) -> pd.DataFrame:
    """Simule des rendements réalistes basés sur les features météo."""
    np.random.seed(42)
    # Rendement blé Béja : base 3.5 t/ha, influencé par pluie et température
    df["rendement_tha"] = (
        3.5
        + df["pluie_14j"] * 0.03
        - df["deficit_7j"].clip(upper=0) * 0.05
        + np.random.normal(0, 0.3, len(df))
    ).clip(1.5, 6.0).round(2)
    return df

def train_model(df: pd.DataFrame):
    features = ["temp_moy_c", "pluie_7j", "pluie_14j",
                 "gdd_cumule", "deficit_7j", "bilan_hydrique"]
    X = df[features].fillna(0)
    y = df["rendement_tha"]

    model = XGBRegressor(n_estimators=100, max_depth=4,
                         learning_rate=0.1, random_state=42)
    scores = cross_val_score(model, X, y, cv=5,
                             scoring="neg_root_mean_squared_error")
    model.fit(X, y)

    print(f"RMSE moyen (CV-5) : {-scores.mean():.3f} t/ha")
    joblib.dump(model, "model.pkl")
    print("Modèle sauvegardé : model.pkl")
    return model

if __name__ == "__main__":
    import sys
    sys.path.append("modules")
    from weather import fetch_meteo
    from fusion import engineer_features

    df = fetch_meteo(36.73, 9.18, "2024-03-01", "2024-05-31")
    df = engineer_features(df)
    df = generate_demo_data(df)
    model = train_model(df)