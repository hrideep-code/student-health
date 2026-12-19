
import streamlit as st
import base64
import re
from pathlib import Path
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def get_supabase():
    if "supabase" not in st.session_state:
        st.session_state.supabase = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )
    return st.session_state.supabase


@st.dialog("Confirm Logout")
def confirm_logout():

    st.markdown("### Are you sure you want to logout?")
    st.write("Your current session will be ended.")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "No, I'm not done yet",
            use_container_width=True,
            key="cancel_logout"
        ):
            st.session_state["show_logout_confirmation"] = False
            st.rerun()

    with col2:
        if st.button(
            "Yes, I'm sure",
            type="primary",
            use_container_width=True,
            key="confirm_logout"
        ):
            get_supabase().auth.sign_out()
            st.session_state.pop("user", None)
            st.session_state.pop("show_logout_confirmation", None)
            st.rerun()


def require_auth():

    if "user" not in st.session_state:

        from styles.theme import apply_theme
        apply_theme()

        logo_path = ASSETS_DIR / "smartvitals_icon.PNG"
        watermark_path = ASSETS_DIR / "watermark.jpg"

        logo_html = ""
        if logo_path.exists():
            logo_base64 = base64.b64encode(
                logo_path.read_bytes()
            ).decode("utf-8")

            logo_html = f"""
                <img class="brand-logo"
                src="data:image/png;base64,{logo_base64}">
            """

        watermark_html = ""
        if watermark_path.exists():
            watermark_base64 = base64.b64encode(
                watermark_path.read_bytes()
            ).decode("utf-8")

            watermark_html = f"""
                <img class="health-watermark"
                src="data:image/jpeg;base64,{watermark_base64}">
            """

        st.markdown("""
        <style>
        /* PAGE */
        .block-container {
            max-width: 1250px;
            padding-top: 2rem;
            padding-bottom: 1rem;
        }

        [data-testid="stSidebar"] {
            display: none;
        }

        /* LEFT SIDE */
        .brand-area {
            padding: 15px 15px 10px 10px;
            min-height: 570px;
        }

        .brand-copy-card {
            background: rgba(255,255,255,0.78);
            border: 1px solid rgba(255,255,255,0.9);
            border-radius: 18px;
            padding: 22px 25px;
            box-shadow: 0 7px 22px rgba(30,75,95,0.07);
            backdrop-filter: blur(8px);
        }

        .brand-logo {
            width: 65px;
            height: 65px;
            object-fit: contain;
            margin-bottom: 12px;
        }

        .brand-title {
            font-size: 32px;
            font-weight: 800;
            letter-spacing: 2px;
            color: #173C50;
        }

        .brand-subtitle {
            font-size: 16px;
            font-weight: 700;
            color: #258F89;
            margin-top: 7px;
        }

        .brand-description {
            font-size: 14px;
            color: #587586;
            line-height: 1.8;
            margin-top: 11px;
        }

        /* ILLUSTRATION */
        .illustration-area {
            width: 100%;
            margin-top: 15px;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .health-watermark {
            display: block;
            width: 100%;
            max-width: 570px;
            height: 370px;
            object-fit: contain;
            object-position: center;
            opacity: 0.92;
            mix-blend-mode: multiply;
        }

        /* LOGIN SIDE */
        .login-heading {
            color: #173C50;
            font-size: 32px;
            font-weight: 800;
            margin-top: 95px;
            margin-bottom: 5px;
        }

        .login-subheading {
            color: #657B8C;
            font-size: 14px;
            margin-bottom: 28px;
        }

        div[data-testid="stForm"] {
            background: rgba(255,255,255,0.42);
            border: 1px solid rgba(37,143,137,0.18);
            border-radius: 15px;
            padding: 18px;
        }

        div.stFormSubmitButton > button {
            background: linear-gradient(
                110deg, #258F89, #42B9A5
            );
            color: white;
            border: none;
            border-radius: 10px;
            font-weight: 700;
            min-height: 46px;
            transition: 0.2s ease;
        }

        div.stFormSubmitButton > button:hover {
            background: #187D79;
            color: white;
            border: none;
            transform: translateY(-2px);
        }

        .login-footer {
            text-align: center;
            color: #173C50;
            font-size: 13px;
            font-weight: 600;
            margin-top: 30px;
            line-height: 1.9;
        }

        @media (max-width: 768px) {
            .brand-area {
                min-height: auto;
                padding: 10px 5px;
            }

            .health-watermark {
                height: 270px;
            }

            .login-heading {
                margin-top: 25px;
            }
        }

        /* SIDEBAR LOGOUT */
        [data-testid="stSidebar"] div.stButton > button {
            background: linear-gradient(120deg, #173C50, #258F89);
            color: #FFFFFF;
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            font-weight: 700;
            min-height: 42px;
            transition: 0.2s ease;
        }

        [data-testid="stSidebar"] div.stButton > button:hover {
            background: linear-gradient(120deg, #258F89, #42B9A5);
            color: #FFFFFF;
            border: 1px solid #42B9A5;
            transform: translateY(-2px);
        }
        
        </style>
        """, unsafe_allow_html=True)

        left, right = st.columns([1.1, 0.9], gap="large")

        # LEFT SIDE
        with left:

            st.html(f"""
            <div class="brand-area">

                <div class="brand-copy-card">

                    {logo_html}

                    <div class="brand-title">
                        SMARTVITALS
                    </div>

                    <div class="brand-subtitle">
                        Student Health Analytics Dashboard
                    </div>

                    <div class="brand-description">
                        Making student health data easier to understand
                        through meaningful analytics and visual insights.
                    </div>

                </div>

                <div class="illustration-area">
                    {watermark_html}
                </div>

            </div>
            """)

        # RIGHT SIDE
        with right:

            st.html("""
            <div class="login-heading">Welcome</div>

            <div class="login-subheading">
                Sign in to continue to your SmartVitals dashboard.
            </div>
            """)

            # LOGIN / REGISTRATION SWITCH
            if "auth_mode" not in st.session_state:
                st.session_state.auth_mode = "login"

            login_tab, signup_tab = st.columns(2)

            with login_tab:
                if st.button(
                    "Sign In",
                    use_container_width=True,
                    type="primary" if st.session_state.auth_mode == "login" else "secondary",
                    key="show_login"
                ):
                    st.session_state.auth_mode = "login"
                    st.rerun()

            with signup_tab:
                if st.button(
                    "Create a New Account",
                    use_container_width=True,
                    type="primary" if st.session_state.auth_mode == "signup" else "secondary",
                    key="show_signup"
                ):
                    st.session_state.auth_mode = "signup"
                    st.rerun()

            # SIGN IN FORM
            if st.session_state.auth_mode == "login":

                with st.form("login_form"):

                    email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password"
                    )

                    submitted = st.form_submit_button(
                        "Sign In",
                        use_container_width=True
                    )

                if submitted:

                    if not email.strip() or not password:
                        st.warning(
                            "Please enter both email and password."
                        )

                    else:
                        try:
                            supabase = get_supabase()

                            response = supabase.auth.sign_in_with_password({
                                "email": email.strip(),
                                "password": password
                            })

                            st.session_state.user = response.user
                            st.session_state.pop("auth_mode", None)
                            st.rerun()

                        except Exception as e:
                            st.error(
                                f"Login failed: {type(e).__name__}: {str(e)}"
                            )

            # CREATE ACCOUNT FORM
            else:

                st.markdown("### Create your SmartVitals account")

                st.caption(
                    "Register using any valid email address."
                )

                with st.form("signup_form"):

                    full_name = st.text_input(
                        "Full Name",
                        placeholder="Enter your full name"
                    )

                    signup_email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email"
                    )

                    signup_password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Create a password"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter your password"
                    )

                    signup_submitted = st.form_submit_button(
                        "Create Account",
                        use_container_width=True
                    )

                if signup_submitted:

                    if not full_name.strip():
                        st.warning("Please enter your full name.")

                    elif not signup_email.strip():
                        st.warning("Please enter your email address.")

                    elif not re.match(
                        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                        signup_email.strip()
                    ):
                        st.warning("Please enter a valid email address.")

                    elif len(signup_password) < 8:
                        st.warning(
                            "Password must contain at least 8 characters."
                        )

                    elif signup_password != confirm_password:
                        st.warning("Passwords do not match.")

                    else:
                        try:
                            supabase = get_supabase()

                            response = supabase.auth.sign_up({
                                "email": signup_email.strip(),
                                "password": signup_password,
                                "options": {
                                    "data": {
                                        "full_name": full_name.strip()
                                    }
                                }
                            })

                            if response.user:
                                st.success(
                                    "Account created successfully. "
                                    "If email confirmation is enabled, "
                                    "check your inbox to confirm your account."
                                )

                                st.session_state.auth_mode = "login"

                            else:
                                st.info(
                                    "Registration submitted. "
                                    "Please check your email if confirmation is required."
                                )

                        except Exception as e:
                            st.error(
                                f"Registration failed: {type(e).__name__}: {str(e)}"
                            )

            st.html("""
            <div class="login-footer">
                SMARTVITALS
                <br>
                Student Health Analytics Dashboard
            </div>
            """)

        st.stop()

    # AUTHENTICATED USER

    st.sidebar.markdown("""
    <style>
    [data-testid="stSidebar"] button[kind="secondary"] {
        background: linear-gradient(120deg, #173C50, #258F89) !important;
        color: #FFFFFF !important;
        border: 1px solid #258F89 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        min-height: 42px !important;
        transition: all 0.2s ease !important;
    }

    [data-testid="stSidebar"] button[kind="secondary"]:hover {
        background: linear-gradient(120deg, #258F89, #42B9A5) !important;
        color: #FFFFFF !important;
        border: 1px solid #42B9A5 !important;
        transform: translateY(-2px);
    }
    </style>
    """, unsafe_allow_html=True)

    if st.sidebar.button("Logout", key="smartvitals_logout"):
        st.session_state["show_logout_confirmation"] = True

    if st.session_state.get("show_logout_confirmation", False):
        confirm_logout()

    st.sidebar.markdown(
        f"""
        <div style="
            background: linear-gradient(120deg, #173C50, #258F89);
            padding: 14px;
            border-radius: 12px;
            margin-top: 12px;
            color: white;
        ">
            <div style="
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1px;
                color: #C9E9E8;
                margin-bottom: 7px;
            ">
                LOGGED IN AS
            </div>
            <div style="
                font-size: 13px;
                font-weight: 700;
                color: white;
                overflow-wrap: anywhere;
            ">
                {st.session_state.user.email}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
