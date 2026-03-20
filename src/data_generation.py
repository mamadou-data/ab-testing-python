"""
data_generation.py

Script de génération de données synthétiques pour un test A/B.
Projet : A/B Testing - Landing Page Optimization

Auteur : Mamadou (Data Analyst)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


# =========================
# CONFIGURATION
# =========================

N_USERS_A = 5000
N_USERS_B = 5000

CONVERSION_RATE_A = 0.10
CONVERSION_RATE_B = 0.12

START_DATE = "2024-01-01"
END_DATE = "2024-01-30"

OUTPUT_PATH = "data/ab_test_data.csv"

SEED = 42


# =========================
# UTILS
# =========================

def generate_dates(n, start_date, end_date):
    """Génère des dates aléatoires entre deux bornes"""
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    delta = (end - start).days

    random_days = np.random.randint(0, delta, n)
    return [start + timedelta(days=int(day)) for day in random_days]


def generate_devices(n):
    """Distribution réaliste des devices"""
    return np.random.choice(
        ["mobile", "desktop", "tablet"],
        size=n,
        p=[0.65, 0.30, 0.05]
    )


def generate_countries(n):
    """Distribution géographique"""
    return np.random.choice(
        ["France", "Belgique", "Sénégal", "Canada"],
        size=n,
        p=[0.55, 0.15, 0.20, 0.10]
    )


def generate_conversion(n, base_rate, device, country):
    """
    Génère une conversion en fonction :
    - du taux de base
    - du device
    - du pays
    """

    probs = []

    for d, c in zip(device, country):
        p = base_rate

        # Effet device
        if d == "mobile":
            p *= 0.9
        elif d == "desktop":
            p *= 1.1

        # Effet pays
        if c == "France":
            p *= 1.1
        elif c == "Sénégal":
            p *= 0.95

        # borne entre 0 et 1
        p = min(max(p, 0), 1)

        probs.append(p)

    return np.random.binomial(1, probs)


# =========================
# CORE FUNCTION
# =========================

def generate_group_data(n_users, group_label, conversion_rate, start_id):
    """Génère les données pour un groupe A ou B"""

    user_ids = np.arange(start_id, start_id + n_users)

    device = generate_devices(n_users)
    country = generate_countries(n_users)
    date = generate_dates(n_users, START_DATE, END_DATE)

    converted = generate_conversion(
        n_users,
        conversion_rate,
        device,
        country
    )

    df = pd.DataFrame({
        "user_id": user_ids,
        "group": group_label,
        "date": date,
        "device": device,
        "country": country,
        "converted": converted
    })

    return df


# =========================
# MAIN PIPELINE
# =========================

def generate_ab_test_dataset():
    """Pipeline complet de génération"""

    np.random.seed(SEED)

    print("🔄 Génération des données...")

    df_a = generate_group_data(
        N_USERS_A,
        "A",
        CONVERSION_RATE_A,
        start_id=1
    )

    df_b = generate_group_data(
        N_USERS_B,
        "B",
        CONVERSION_RATE_B,
        start_id=N_USERS_A + 1
    )

    df = pd.concat([df_a, df_b], ignore_index=True)

    # Ajout de features utiles
    df["day_of_week"] = df["date"].dt.day_name()
    df["is_weekend"] = df["day_of_week"].isin(["Saturday", "Sunday"]).astype(int)

    print("✅ Données générées avec succès")

    return df


# =========================
# EXPORT
# =========================

def save_dataset(df, path):
    """Sauvegarde du dataset"""
    df.to_csv(path, index=False)
    print(f"💾 Dataset sauvegardé ici : {path}")


# =========================
# EXECUTION
# =========================

if __name__ == "__main__":

    df = generate_ab_test_dataset()

    print("\n📊 Aperçu des données :")
    print(df.head())

    print("\n📈 Taille du dataset :", df.shape)

    print("\n📊 Taux de conversion par groupe :")
    print(df.groupby("group")["converted"].mean())

    save_dataset(df, OUTPUT_PATH)