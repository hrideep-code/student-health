
import streamlit as st


def apply_theme():

    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        /* PAGE BACKGROUND */
        .stApp {
            background:
                radial-gradient(
                    ellipse at top left,
                    #174B46 0%,
                    transparent 42%
                ),
                radial-gradient(
                    ellipse at bottom right,
                    #174B46 0%,
                    transparent 42%
                ),
                linear-gradient(
                    125deg,
                    #DCE8FA 0%,
                    #E2F2F0 50%,
                    #B9DED9 100%
                );

            font-family: 'Inter', sans-serif;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        /* HEADINGS */
        h1, h2, h3 {
            color: #16324F !important;
            font-weight: 650 !important;
            letter-spacing: -0.3px;
        }

        h1 { font-size: 30px !important; }
        h2 { font-size: 28px !important; }
        h3 { font-size: 18px !important; }

        /* SIDEBAR */
        [data-testid="stSidebar"] {
            background: #102A43;
            border-right: 1px solid #1E3A56;
        }

        [data-testid="stSidebar"] * {
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #C4D5E5;
        }

        [data-testid="stSidebarNav"] a {
            border-radius: 8px;
            margin: 2px 0;
        }

        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: rgba(105, 209, 204, 0.14);
            color: #FFFFFF !important;
            font-weight: 700;
        }

        /* METRIC CARDS */
        [data-testid="stMetric"] {
            background: #FFFFFF;
            padding: 18px 20px;
            border: 1px solid #E1E8EF;
            border-radius: 12px;
            border-top: 3px solid #159A9C;
            box-shadow: 0 5px 18px rgba(22, 50, 79, 0.06);
            min-height: 112px;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-7px);
            box-shadow: 0 10px 24px rgba(22, 50, 79, 0.16);
            border-color: #159A9C;
        }

        [data-testid="stMetricLabel"] {
            color: #64748B !important;
            font-size: 13px;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #16324F !important;
            font-size: 30px;
            font-weight: 750;
        }

        /* CHART CONTAINERS */
        [data-testid="stPlotlyChart"] {
            background: transparent;
            border: none;
            border-radius: 12px;
            padding: 0;
            box-shadow: none;
        }

        /* GENERAL CONTAINERS */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: transparent;
            border-color: #E1E8EF !important;
            border-radius: 12px;
            box-shadow: none;
        }

        /* EXPANDER */
        [data-testid="stExpander"] {
            background: rgba(255, 255, 255, 0.85);
            border: 1px solid #159A9C !important;
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(21, 154, 156, 0.12);
            overflow: hidden;
        }

        [data-testid="stExpander"] summary {
            background: rgba(255, 255, 255, 0.95);
            color: #16324F;
            font-weight: 700;
            padding: 14px 18px;
        }

        [data-testid="stExpander"] details > div {
            background: rgba(255, 255, 255, 0.75);
            padding: 16px;
        }

        /* STUDENT RECORDS CONTAINER */
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stDataFrame"]) {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid #159A9C !important;
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(21, 154, 156, 0.12);
        }

        /* INPUTS */
        [data-baseweb="select"] > div {
            border-color: #CBD5E1;
            border-radius: 8px;
            background: #FFFFFF;
        }

        /* BUTTONS */
        .stButton > button,
        [data-testid="stPageLink"] a {
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        .stButton > button[kind="primary"] {
            background: #159A9C;
            border-color: #159A9C;
            color: white;
        }

        .stButton > button[kind="primary"]:hover {
            background: #117F81;
            border-color: #117F81;
        }

        /* NAVIGATION BUTTON BOXES */
        [data-testid="stPageLink"] {
            background: rgba(255, 255, 255, 0.80);
            border: 1px solid #FFFFFF;
            border-radius: 12px;
            padding: 10px 12px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(50, 65, 110, 0.12);
            transition: all 0.2s ease;
        }

        [data-testid="stPageLink"]:hover {
            background: #FFFFFF;
            border: 1px solid #159A9C;
            box-shadow: 0 6px 18px rgba(50, 65, 110, 0.18);
            transform: translateY(-2px);
        }

        [data-testid="stPageLink"] a {
            justify-content: center;
            color: #263B68 !important;
            font-weight: 700;
            text-decoration: none;
        }

        [data-testid="stPageLink"] a:hover {
            color: #117F81 !important;
        }

        /* DASHBOARD CARDS */
        [class*="st-key-dashboard_card_"] {
            background: rgba(255, 255, 255, 0.82) !important;
            border: 1px solid rgba(255, 255, 255, 0.95) !important;
            border-radius: 16px !important;
            box-shadow: 0 6px 18px rgba(22, 50, 79, 0.10);
            padding: 12px;
            min-height: 260px;
            transform: translateY(-2px);
            transition: all 0.25s ease;
        }

        [class*="st-key-dashboard_card_"]:hover {
            background: #FFFFFF !important;
            border-color: #159A9C !important;
            box-shadow: 0 12px 26px rgba(22, 50, 79, 0.17);
            transform: translateY(-9px);
        }

        /* DATA TABLE */
        [data-testid="stDataFrame"] {
            background: #FFFFFF;
            border: 1px solid #E1E8EF;
            border-radius: 12px;
            overflow: hidden;
        }

        [data-testid="stDataFrame"] [role="columnheader"] {
            background: #F8FAFC;
            color: #475569;
            font-weight: 700;
        }

        /* ALERTS */
        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        /* DIVIDERS */
        hr {
            border-color: #DCE5ED;
            margin-top: 1.5rem;
            margin-bottom: 1.5rem;
        }

        /* SMARTVITALS BRAND BANNER */
        .sv-brand-banner {
            background: linear-gradient(135deg, #16324F 0%, #1D4E6F 100%);
            padding: 20px 24px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 8px 24px rgba(22, 50, 79, 0.12);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 14px;
        }

        .sv-brand-banner img {
            width: 58px;
            height: 58px;
            object-fit: contain;
        }

        .sv-brand-banner span {
            color: #69D1CC;
            font-size: 26px;
            font-weight: 800;
            letter-spacing: 1.8px;
        }

        /* ANALYSIS SECTION CARDS */
        .analysis-section {
            background: rgba(255, 255, 255, 0.85);
            border-left: 5px solid #159A9C;
            border-radius: 10px;
            padding: 14px 18px;
            margin: 24px 0 12px 0;
            box-shadow: 0 4px 12px rgba(22, 50, 79, 0.08);
        }
        /* EYESIGHT SECTION CARD HOVER */

        .eyesight-distribution-card,
        .colour-vision-distribution-card {
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .eyesight-distribution-card:hover,
        .colour-vision-distribution-card:hover {
            transform: translateY(-7px);
            box-shadow: 0 12px 26px rgba(22, 50, 79, 0.17);
        }

        [class*="st-key-color_detail_card"] {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #DDE7EF;
            border-radius: 16px;
            padding: 18px 20px 12px 20px;
            box-shadow: 0 8px 22px rgba(22, 50, 79, 0.09);
        }

        .color-detail-heading {
            margin-top: 4px;
            margin-bottom: 14px;
        }
        .analysis-section h2 {
            color: #16324F !important;
            font-size: 24px !important;
            font-weight: 750 !important;
            margin: 0 0 5px 0;
        }

        .analysis-section p {
            color: #475569;
            font-size: 14px;
            margin: 0;
        }

        /* =====================================
           OVERVIEW PAGE - ALL CHART CARD HOVERS
           ===================================== */

        .st-key-overview_year_collection_card,
        .st-key-overview_trend_card,
        .st-key-overview_month_card,
        .st-key-overview_gender_card,
        .st-key-overview_class_card {
            position: relative;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .st-key-overview_year_collection_card:hover,
        .st-key-overview_trend_card:hover,
        .st-key-overview_month_card:hover,
        .st-key-overview_gender_card:hover,
        .st-key-overview_class_card:hover {
            transform: translateY(-7px);
            box-shadow: 0 12px 26px rgba(22, 50, 79, 0.17);
            z-index: 5;
        }
        /* OTHER HEALTH INDICATORS - LIFT THE WHOLE CARD SURFACE */

        .st-key-health_blood_chart_card,
        .st-key-health_bmi_chart_card,
        .st-key-health_height_gender_card,
        .st-key-health_weight_gender_card,
        .st-key-health_height_class_card,
        .st-key-health_weight_class_card {
            position: relative;
            background: #FFFFFF !important;
            border: 1px solid #E1E8EF !important;
            border-radius: 16px !important;
            padding: 10px;
            box-shadow: 0 6px 18px rgba(22, 50, 79, 0.10);
            transition: transform 0.25s ease, box-shadow 0.25s ease,
                        border-color 0.25s ease;
            z-index: 0;
        }

        .st-key-health_blood_chart_card:hover,
        .st-key-health_bmi_chart_card:hover,
        .st-key-health_height_gender_card:hover,
        .st-key-health_weight_gender_card:hover,
        .st-key-health_height_class_card:hover,
        .st-key-health_weight_class_card:hover {
            transform: translateY(-7px);
            border-color: #159A9C !important;
            box-shadow: 0 12px 26px rgba(22, 50, 79, 0.17);
            z-index: 5;
        }

        /* Keep nested Streamlit surfaces transparent so the card stays seamless. */
        .st-key-health_blood_chart_card [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-health_bmi_chart_card [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-health_height_gender_card [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-health_weight_gender_card [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-health_height_class_card [data-testid="stVerticalBlockBorderWrapper"],
        .st-key-health_weight_class_card [data-testid="stVerticalBlockBorderWrapper"] {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }

        /* The chart itself must not lift away from its card on hover. */
        .st-key-health_blood_chart_card [data-testid="stPlotlyChart"],
        .st-key-health_bmi_chart_card [data-testid="stPlotlyChart"],
        .st-key-health_height_gender_card [data-testid="stPlotlyChart"],
        .st-key-health_weight_gender_card [data-testid="stPlotlyChart"],
        .st-key-health_height_class_card [data-testid="stPlotlyChart"],
        .st-key-health_weight_class_card [data-testid="stPlotlyChart"] {
            background: transparent !important;
            border: none !important;
            border-radius: 12px;
            padding: 0;
            box-shadow: none !important;
            transform: none !important;
        }
        /* EYESIGHT ANALYSIS - RAISED CHART CARDS */

        .st-key-eyesight_distribution_chart_card,
        .st-key-eyesight_color_chart_card {
            background: #FFFFFF !important;
            border: 1px solid #E1E8EF;
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(22, 50, 79, 0.06);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .st-key-eyesight_distribution_chart_card:hover,
        .st-key-eyesight_color_chart_card:hover {
            transform: translateY(-7px);
            box-shadow: 0 12px 26px rgba(22, 50, 79, 0.17);
            z-index: 5;
        }
        /* EYESIGHT ANALYSIS CARDS */
        .analysis-section {
            border-radius: 18px !important;
            overflow: hidden;
            margin-bottom: 24px !important;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .analysis-section:hover {
            transform: translateY(-6px);
            box-shadow: 0 12px 25px rgba(23, 60, 80, 0.16);
        }
        /* OVERALL EYESIGHT PIE CHART */
        .st-key-overall_eyesight_status_chart_card {
            border-radius: 18px !important;
            overflow: hidden;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
            margin-bottom: 30px !important;
        }

        .st-key-overall_eyesight_status_chart_card:hover {
            transform: translateY(-6px);
            box-shadow: 0 12px 25px rgba(23, 60, 80, 0.16);
        }
        /* EYESIGHT AND COLOUR VISION CHART CARDS */
        .st-key-eyesight_distribution_chart_card,
        .st-key-eyesight_color_chart_card {
            border-radius: 18px !important;
            overflow: hidden;
        }

        /* OVERALL EYESIGHT DRILL-DOWN CARD */
        .overall-eyesight-detail-card {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid #D5E2ED;
            border-radius: 18px;
            padding: 25px;
            box-shadow: 0 5px 18px rgba(23, 60, 80, 0.07);
        }

        /* OVERALL EYESIGHT DETAIL CARD */
        .st-key-overall_eyesight_detail_card {
            background: rgba(255, 255, 255, 0.92) !important;
            border: 1px solid #D5E2ED !important;
            border-radius: 18px !important;
            padding: 24px !important;
            box-shadow: 0 5px 18px rgba(23, 60, 80, 0.08) !important;
        }
    </style>
    """, unsafe_allow_html=True)