"""Dashboard Streamlit ClimateWatch RDC — lit uniquement les tables Gold."""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "climatewatch.duckdb"
QUALITY = ROOT / "data" / "quality" / "latest_transform.json"

st.set_page_config(page_title="ClimateWatch RDC", layout="wide")


@st.cache_resource
def connect():
    if not DB.exists():
        st.error("Warehouse introuvable. Lancer `make ingest && make transform` puis recharger.")
        st.stop()
    return duckdb.connect(str(DB), read_only=True)


@st.cache_data
def load_tables():
    con = connect()
    fact = con.execute(
        """
        SELECT f.*, c.city_name, c.province
        FROM gold.fact_climate f
        JOIN gold.dim_city c ON c.city_key = f.city_key
        """
    ).df()
    monthly = con.execute(
        """
        SELECT m.*, c.city_name, c.province
        FROM gold.mart_monthly_climate m
        JOIN gold.dim_city c ON c.city_key = m.city_key
        """
    ).df()
    yearly = con.execute(
        """
        SELECT y.*, c.city_name, c.province
        FROM gold.mart_yearly_climate y
        JOIN gold.dim_city c ON c.city_key = y.city_key
        """
    ).df()
    anomalies = con.execute(
        """
        SELECT a.*, c.city_name, c.province
        FROM gold.mart_anomalies a
        JOIN gold.dim_city c ON c.city_key = a.city_key
        """
    ).df()
    coverage = con.execute(
        """
        SELECT v.*, c.city_name, c.province
        FROM gold.mart_coverage v
        JOIN gold.dim_city c ON c.city_id = v.city_id
        """
    ).df()
    cities = con.execute("SELECT * FROM gold.dim_city ORDER BY city_name").df()
    return fact, monthly, yearly, anomalies, coverage, cities


def main() -> None:
    st.title("ClimateWatch RDC")
    st.caption(
        "Plateforme d'analyse climatique — données NASA POWER (produits grillés / assimilés, "
        "pas des stations locales). Les seuils affichés sont analytiques, pas des alertes officielles."
    )

    fact, monthly, yearly, anomalies, coverage, cities = load_tables()
    fact["obs_date"] = pd.to_datetime(fact["obs_date"])
    anomalies["obs_date"] = pd.to_datetime(anomalies["obs_date"])

    with st.sidebar:
        st.header("Filtres")
        city_names = cities["city_name"].tolist()
        selected = st.multiselect("Villes", city_names, default=city_names)
        min_d, max_d = fact["obs_date"].min().date(), fact["obs_date"].max().date()
        period = st.date_input("Période", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        rain_thr = st.slider("Seuil fortes précipitations (mm/jour)", 5.0, 50.0, 20.0, 1.0)
        hot_thr = st.slider("Seuil journée chaude Tmax (°C)", 28.0, 40.0, 32.0, 0.5)
        st.markdown("Source : [NASA POWER Daily API](https://power.larc.nasa.gov/)")

    if not selected:
        st.warning("Sélectionner au moins une ville.")
        st.stop()
    if not isinstance(period, tuple) or len(period) != 2:
        st.stop()
    start, end = pd.to_datetime(period[0]), pd.to_datetime(period[1])

    f = fact[fact["city_name"].isin(selected) & fact["obs_date"].between(start, end)].copy()
    m = monthly[monthly["city_name"].isin(selected)].copy()
    y = yearly[yearly["city_name"].isin(selected) & yearly["year_complete"]].copy()
    a = anomalies[anomalies["city_name"].isin(selected) & anomalies["obs_date"].between(start, end)].copy()
    f["is_heavy_rain"] = (f["precipitation"] >= rain_thr).astype(int)
    f["is_hot_day"] = (f["temperature_max"] >= hot_thr).astype(int)

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Observations", f"{len(f) / 1000:.1f} k")
    k2.metric("Villes", f["city_id"].nunique())
    k3.metric("T° moyenne", f"{f['temperature_avg'].mean():.1f} °C")
    k4.metric("Jours pluie ≥ seuil", int(f["is_heavy_rain"].sum()))
    k5.metric("Jours Tmax ≥ seuil", int(f["is_hot_day"].sum()))

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Vue générale", "Évolution temporelle", "Comparaison géographique", "Événements et anomalies", "Qualité / couverture"]
    )

    with tab1:
        st.subheader("Tendance annuelle (années complètes uniquement)")
        fig = px.line(y, x="year", y="avg_temp", color="city_name", markers=True, labels={"avg_temp": "T° moyenne (°C)", "year": "Année"})
        st.plotly_chart(fig, width="stretch")
        st.info(
            "Insight : comparer les niveaux moyens entre villes, sans en déduire une causalité. "
            "Kinshasa reste la ville prioritaire ; les écarts régionaux reflètent aussi l'altitude et le régime des pluies."
        )

    with tab2:
        city = st.selectbox("Ville (série quotidienne)", selected)
        variable = st.selectbox(
            "Variable",
            ["temperature_avg", "temperature_max", "temperature_min", "precipitation", "humidity", "wind_speed"],
            format_func=lambda x: {
                "temperature_avg": "Température moyenne (°C)",
                "temperature_max": "Température maximale (°C)",
                "temperature_min": "Température minimale (°C)",
                "precipitation": "Précipitations (mm/jour)",
                "humidity": "Humidité relative (%)",
                "wind_speed": "Vent 10 m (m/s)",
            }[x],
        )
        serie = f[f["city_name"] == city]
        fig = px.line(serie, x="obs_date", y=variable, labels={"obs_date": "Date", variable: variable})
        st.plotly_chart(fig, width="stretch")
        monthly_city = (
            serie.assign(year=serie["obs_date"].dt.year, month=serie["obs_date"].dt.month)
            .groupby(["year", "month"], as_index=False)
            .agg(avg_temp=("temperature_avg", "mean"), rainfall_total=("precipitation", "sum"))
        )
        c1, c2 = st.columns(2)
        c1.plotly_chart(px.line(monthly_city, x="month", y="avg_temp", color="year", title="T° moyenne mensuelle"), width="stretch")
        c2.plotly_chart(px.bar(monthly_city, x="month", y="rainfall_total", color="year", title="Cumul mensuel de pluie (mm)"), width="stretch")

    with tab3:
        agg = (
            f.groupby(["city_name", "province"], as_index=False)
            .agg(
                avg_temp=("temperature_avg", "mean"),
                max_temp=("temperature_max", "max"),
                rainfall_total=("precipitation", "sum"),
                heavy_rain_days=("is_heavy_rain", "sum"),
                hot_days=("is_hot_day", "sum"),
            )
            .sort_values("avg_temp", ascending=False)
        )
        st.plotly_chart(px.bar(agg, x="city_name", y="avg_temp", color="province", title="Température moyenne par ville"), width="stretch")
        st.plotly_chart(px.bar(agg, x="city_name", y="rainfall_total", color="province", title="Cumul de précipitations sur la période (mm)"), width="stretch")
        st.dataframe(agg, width="stretch")

    with tab4:
        st.markdown(
            f"Seuils **analytiques** choisis pour le projet : pluie ≥ **{rain_thr:.0f} mm/jour**, "
            f"Tmax ≥ **{hot_thr:.1f} °C**. Ce ne sont pas des seuils officiels de catastrophe."
        )
        events = f[(f["is_heavy_rain"] == 1) | (f["is_hot_day"] == 1)][
            ["obs_date", "city_name", "temperature_max", "precipitation", "is_heavy_rain", "is_hot_day"]
        ].sort_values("obs_date", ascending=False)
        st.dataframe(events.head(500), width="stretch")
        freq = (
            f.assign(year=f["obs_date"].dt.year)
            .groupby(["year", "city_name"], as_index=False)
            .agg(heavy_rain_days=("is_heavy_rain", "sum"), hot_days=("is_hot_day", "sum"))
        )
        st.plotly_chart(px.bar(freq, x="year", y="heavy_rain_days", color="city_name", title="Fréquence annuelle des jours de fortes pluies"), width="stretch")
        st.subheader("Anomalie de température vs baseline 1991–2020")
        st.plotly_chart(
            px.line(a, x="obs_date", y="temp_anomaly", color="city_name", labels={"temp_anomaly": "Écart à la baseline (°C)"}),
            width="stretch",
        )

    with tab5:
        st.dataframe(coverage, width="stretch")
        if QUALITY.exists():
            st.json(json.loads(QUALITY.read_text(encoding="utf-8")))
        missing = int(f["has_missing"].sum())
        st.write(f"Lignes avec au moins une valeur manquante dans la sélection : **{missing}**")
        st.caption("Les valeurs POWER égales à -999 sont converties en NULL et conservées comme absence, pas imputées.")


if __name__ == "__main__":
    main()
