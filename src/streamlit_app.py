import streamlit as st

from src.data_service import get_assets_by_client, get_clients, get_top_risk_assets, score_asset


st.set_page_config(
    page_title="Global Peril Diagnostics",
    page_icon=":bar_chart:",
    layout="wide",
)


@st.cache_data
def load_clients():
    return get_clients()


def format_score(value):
    return f"{value:.2f} / 100"


st.title("Global Peril Diagnostics")
st.caption("Property-level peril risk scoring demonstration")
st.info("Synthetic demonstration data only. Scores and assumptions require expert review before production use.")

peril = st.selectbox("Peril", ["Wildfire"], index=0)
clients = load_clients()

if not clients:
    st.error("No clients were found in the configured data files.")
    st.stop()

client = st.selectbox("Client", clients)
client_assets = get_assets_by_client(client)

if not client_assets:
    st.warning("No assets were found for this client.")
    st.stop()

asset_options = {
    f"{asset['Asset_ID']} | {asset['Business_Criticality']} | ${asset['TIV_USD_Million']}M": asset["Asset_ID"]
    for asset in client_assets
}
asset_label = st.selectbox("Asset", list(asset_options))
asset_id = asset_options[asset_label]

if st.button("Calculate Peril Risk Scores", type="primary"):
    try:
        result = score_asset(asset_id, peril.lower())
        st.session_state["selected_result"] = result
        st.session_state["selected_client"] = client
    except ValueError as error:
        st.error(str(error))

result = st.session_state.get("selected_result")
if result and st.session_state.get("selected_client") == client:
    st.subheader(f"Results for {result['asset_id']}")
    summary = st.columns(4)
    summary[0].metric("Hazard score", format_score(result["hazard_score"]))
    summary[1].metric("Vulnerability score", format_score(result["vulnerability_score"]))
    summary[2].metric("Overall risk", format_score(result["overall_risk_score"]))
    summary[3].metric("Risk band", result["risk_band"])

    details, drivers = st.columns(2)
    with details:
        st.subheader("Asset information")
        st.json(
            {
                "Peril": result["peril"],
                "Client": result["client"],
                "Latitude": result["latitude"],
                "Longitude": result["longitude"],
                "TIV (USD million)": result["tiv_usd_million"],
                "Business criticality": result["business_criticality"],
                "Occupancy": result["occupancy"],
                "Construction": result["construction_type"],
                "Year built": result["year_built"],
            }
        )
    with drivers:
        st.subheader("Top hazard drivers")
        contributions = result["weighted_contributions"]
        for driver in result["top_drivers"]:
            st.write(f"**{driver.replace('_', ' ').title()}**: {contributions[driver]:.2f} points")
            st.progress(min(max(contributions[driver] / 45, 0.0), 1.0))

    st.subheader("Wildfire hazard features")
    st.dataframe(result["hazard_features"], use_container_width=True)

    st.subheader(f"Top 3 highest-risk assets for {client}")
    st.dataframe(get_top_risk_assets(client, peril.lower()), use_container_width=True, hide_index=True)