from pathlib import Path

import streamlit as st

from app.backend import load_fits, detect_transit, run_experimental_search
from app.visualizations import (
    lightcurve_plot,
    periodogram_plot
)

from app.vetting_ui import display_vetting
from app.candidates_ui import display_candidates
from app.validation_ui import display_validation
from app.io_tools import load_csv, display_report


st.set_page_config(
    page_title="ORION",
    page_icon="✦",
    layout="wide"
)


@st.cache_data(show_spinner=False)
def prepare_data(file_bytes, format_name, version):

    if format_name == "csv":
        return load_csv(file_bytes)

    return load_fits(file_bytes)


st.sidebar.title("✦ ORION")

page = st.sidebar.radio(
    "WORKSTATION",
    [
        "Overview",
        "Data Input",
        "Transit Detection",
        "Signal Vetting",
        "Experimental Validation",
        "Analysis Report"
    ]
)

st.title("O R I O N")

st.caption(
    "Exoplanet Detection & Signal Vetting"
)

st.divider()


# ==================================================
# OVERVIEW
# ==================================================

if page == "Overview":

    st.header("Scientific Workstation")

    a, b, c = st.columns(3)

    a.metric("Stars tested", 10)
    b.metric("Multi-star injection trials", 500)
    c.metric("Independent validation targets", 29)

    st.markdown("""
    ORION investigates periodic stellar brightness
    variations to identify potential planetary
    transits and astrophysical mimics.
    """)

    st.subheader("Analysis Workflow")

    st.markdown("""
    1. Acquire and preprocess stellar observations.
    2. Search for periodic transit-like signals.
    3. Investigate five ranked BLS candidates.
    4. Extract astrophysical classification features.
    5. Examine experimental validation results.
    6. Export the scientific analysis report.
    """)

    st.info("Begin by selecting Data Input.")


# ==================================================
# DATA INPUT
# ==================================================

elif page == "Data Input":

    st.header("Stellar Data Acquisition")

    source = st.radio(
        "Data source",
        [
            "Local reference dataset",
            "Upload FITS",
            "Upload CSV"
        ],
        horizontal=True
    )

    file_bytes = None
    filename = None
    format_name = "fits"

    if source == "Local reference dataset":

        files = sorted(
            Path("data/raw").rglob("*_lc.fits")
        )

        if files:

            selected = st.selectbox(
                "Select FITS dataset",
                files,
                format_func=lambda p: p.name
            )

            file_bytes = selected.read_bytes()
            filename = selected.name

        else:

            st.warning("No local FITS files found.")

    elif source == "Upload FITS":

        uploaded = st.file_uploader(
            "Upload TESS SPOC light curve",
            type=["fits"]
        )

        if uploaded is not None:

            file_bytes = uploaded.getvalue()
            filename = uploaded.name

    elif source == "Upload CSV":

        format_name = "csv"

        st.info(
            "Required columns: time_btjd, flux, "
            "flux_err. Flux and uncertainty must "
            "have identical units."
        )

        st.caption(
            "CSV observations must already be "
            "appropriately quality-filtered."
        )

        uploaded = st.file_uploader(
            "Upload stellar light curve",
            type=["csv"]
        )

        if uploaded is not None:

            file_bytes = uploaded.getvalue()
            filename = uploaded.name

    if file_bytes is not None:

        if st.button(
            "Load and preprocess",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Processing observations..."
                ):

                    data = prepare_data(
                        file_bytes,
                        format_name,
                        version="orion_v2"
                    )

                st.session_state["data"] = data
                st.session_state["filename"] = filename

                st.session_state.pop(
                    "detection", None
                )

                st.session_state.pop(
                    "vetting", None
                )
                st.session_state.pop("adaptive_analysis", None)

                st.success(
                    "Dataset successfully processed."
                )

            except Exception as error:

                st.error(str(error))

    if "data" in st.session_state:

        data = st.session_state["data"]

        st.caption(
            f"Active dataset: "
            f"{st.session_state['filename']}"
        )

        a, b, c = st.columns(3)

        a.metric(
            "Input observations",
            data["input_observations"]
        )

        b.metric(
            "Retained observations",
            data["retained_observations"]
        )

        c.metric(
            "Removed observations",
            data["removed_observations"]
        )

        st.plotly_chart(
            lightcurve_plot(data),
            use_container_width=True
        )


# ==================================================
# TRANSIT DETECTION
# ==================================================

elif page == "Transit Detection":

    st.header("Periodic Transit Search")

    if "data" not in st.session_state:

        st.warning(
            "Load a dataset from Data Input first."
        )

    else:

        data = st.session_state["data"]

        st.caption(st.session_state["filename"])

        if st.button("Run Baseline BLS Search", type="primary"):
            st.session_state.pop("detection", None)
            st.session_state.pop("adaptive_analysis", None)
            try:
                with st.spinner("Searching original light curve..."):
                    st.session_state["detection"] = detect_transit(data)
            except Exception as error:
                st.error(str(error))

        if "detection" in st.session_state:
            result = st.session_state["detection"]
            st.subheader("Original BLS periodogram")
            st.plotly_chart(periodogram_plot(result), use_container_width=True)
            display_candidates(data, result, branch="baseline")

            st.divider()
            st.subheader("Experimental adaptive extraction")
            st.caption("Optional oscillation correction; tested on a limited stellar sample. "
                       "Original observations and baseline results are preserved.")
            if st.button("Run Experimental Adaptive Search"):
                st.session_state.pop("adaptive_analysis", None)
                try:
                    with st.spinner("Evaluating selective correction and BLS..."):
                        corrected, adaptive_result, diagnostics = run_experimental_search(data)
                    st.session_state["adaptive_analysis"] = {
                        "data": corrected, "detection": adaptive_result,
                        "diagnostics": diagnostics
                    }
                except Exception as error:
                    st.error(str(error))

            if "adaptive_analysis" in st.session_state:
                analysis = st.session_state["adaptive_analysis"]
                d = analysis["diagnostics"]
                a, b, c = st.columns(3)
                a.metric("Correction applied", "Yes" if d["correction_applied"] else "No")
                b.metric("Components removed", d["components_removed"])
                c.metric("Scatter change", f"{d['scatter_reduction_percent']:.2f}%")
                st.caption(f"Stopping reason: {d['stopping_reason']}")
                if d["components"]:
                    st.dataframe(d["components"], use_container_width=True)
                st.plotly_chart(
                    periodogram_plot(analysis["detection"]),
                    use_container_width=True,
                    key = "adaptive_periodogram"
                )
                display_candidates(analysis["data"], analysis["detection"],
                                   branch="adaptive")

            st.warning("BLS candidates are not confirmed exoplanets. "
                       "Experimental physical scores are not planet probabilities.")


# ==================================================
# SIGNAL VETTING
# ==================================================

elif page == "Signal Vetting":

    display_vetting()


# ==================================================
# EXPERIMENTAL VALIDATION
# ==================================================

elif page == "Experimental Validation":

    display_validation()


# ==================================================
# ANALYSIS REPORT
# ==================================================

elif page == "Analysis Report":

    display_report()