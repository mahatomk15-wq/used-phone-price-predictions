import streamlit as st
import json
import hashlib
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent
USERS_PATH = BASE_DIR.parent / "auth" / "users.json"

# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def load_users() -> dict:
    if USERS_PATH.exists():
        with open(USERS_PATH, "r") as f:
            return json.load(f)
    return {}

def save_users(users: dict):
    with open(USERS_PATH, "w") as f:
        json.dump(users, f, indent=2)

def check_credentials(username: str, password: str) -> bool:
    users = load_users()
    if username not in users:
        return False
    stored = users[username]
    return stored == hash_password(password) or stored == password

def reset_password(username: str, new_password: str) -> bool:
    users = load_users()
    if username not in users:
        return False
    users[username] = hash_password(new_password)
    save_users(users)
    return True

def user_exists(username: str) -> bool:
    return username in load_users()

def migrate_plain_passwords():
    users = load_users()
    updated = False
    for u, pwd in users.items():
        if len(pwd) != 64:
            users[u] = hash_password(pwd)
            updated = True
    if updated:
        save_users(users)


# ══════════════════════════════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════════════════════════════
def inject_css():
    st.markdown("""
    <style>

    /* ── Page ── */
    .stApp {
        background-color: #2ECC9A !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    #MainMenu, footer, header { visibility: hidden; }
    [data-testid="stDecoration"]  { display: none !important; }
    [data-testid="stToolbar"]     { display: none !important; }

    /* ── Centered narrow layout ── */
    .block-container {
        max-width: 420px !important;
        padding-top: 5vh !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
        padding-bottom: 2rem !important;
    }

    /* ══════════════════════════════════════
       CARD
    ══════════════════════════════════════ */
    .card-header {
        border-radius: 16px 16px 0 0;
        padding: 28px 32px 22px;
        text-align: center;
    }
    .card-header h2 {
        color: #fff;
        font-size: 24px;
        font-weight: 700;
        margin: 0 0 4px 0;
        letter-spacing: 0.3px;
    }
    .card-header p {
        color: rgba(255,255,255,0.82);
        font-size: 13px;
        margin: 0;
    }
    .card-body {
        background: #ffffff;
        border-radius: 0 0 16px 16px;
        box-shadow: 0 16px 48px rgba(0,0,0,0.14);
        padding: 24px 24px 20px 24px;
        display: flex;
        flex-direction: column;
        gap: 14px;
    }

    /* ══════════════════════════════════════
       ICON + INPUT ROW  (st.columns trick)
    ══════════════════════════════════════ */
    [data-testid="stHorizontalBlock"] {
        gap: 0 !important;
        align-items: stretch !important;
        margin-bottom: 0 !important;
        padding: 0 !important;
    }
    /* Icon column */
    [data-testid="stHorizontalBlock"] > div:first-child {
        flex: 0 0 48px !important;
        max-width: 48px !important;
        min-width: 48px !important;
        padding: 0 !important;
    }
    /* Input column */
    [data-testid="stHorizontalBlock"] > div:last-child {
        flex: 1 !important;
        padding: 0 !important;
    }
    [data-testid="stHorizontalBlock"] [data-testid="stTextInput"] {
        padding: 0 !important;
        margin: 0 !important;
    }
    [data-testid="stHorizontalBlock"] [data-testid="stTextInput"] > div {
        border-left: none !important;
        border-radius: 0 10px 10px 0 !important;
    }
    [data-testid="stHorizontalBlock"]
        [data-testid="stTextInput"] > div:focus-within {
        border-color: #29B589 !important;
        border-left: none !important;
    }

    /* ══════════════════════════════════════
       ALL TEXT INPUTS
    ══════════════════════════════════════ */
    [data-testid="stTextInput"] { margin: 0 !important; padding: 0 !important; }
    [data-testid="stTextInput"] label { display: none !important; }
    [data-testid="stTextInput"] > div {
        border: 1.8px solid #e2e8f0 !important;
        border-radius: 10px !important;
        background: #fff !important;
        box-shadow: none !important;
        padding: 0 !important;
        transition: border-color 0.2s !important;
    }
    [data-testid="stTextInput"] > div:focus-within {
        border-color: #29B589 !important;
        box-shadow: 0 0 0 3px rgba(41,181,137,0.12) !important;
    }
    [data-testid="stTextInput"] > div > div {
        border: none !important;
        background: transparent !important;
        box-shadow: none !important;
    }
    [data-testid="stTextInput"] input {
        border: none !important;
        background: transparent !important;
        box-shadow: none !important;
        padding: 13px 14px !important;
        font-size: 14px !important;
        color: #374151 !important;
        height: 48px !important;
    }
    [data-testid="stTextInput"] input:focus {
        outline: none !important;
        box-shadow: none !important;
    }
    [data-testid="stTextInput"] input::placeholder { color: #9ca3af !important; }

    /* ══════════════════════════════════════
       FORGOT PASSWORD  — plain text link
       (NOT a button — uses a checkbox hack)
    ══════════════════════════════════════ */
    .forgot-link-wrap {
        margin: -4px 0 2px 0;
    }
    .forgot-link-wrap a {
        color: #29B589;
        font-size: 13.5px;
        font-weight: 500;
        text-decoration: none;
        cursor: pointer;
        display: inline-block;
    }
    .forgot-link-wrap a:hover {
        text-decoration: underline;
        color: #1fa070;
    }

    /* Hide the real streamlit checkbox but keep it clickable */
    .forgot-checkbox [data-testid="stCheckbox"] {
        position: absolute;
        opacity: 0;
        pointer-events: all;
        width: 160px;
        height: 24px;
        cursor: pointer;
        z-index: 10;
    }
    .forgot-checkbox {
        position: relative;
        height: 24px;
        display: inline-block;
    }

    /* ══════════════════════════════════════
       MAIN BUTTON
    ══════════════════════════════════════ */
    [data-testid="stButton"] > button {
        background: linear-gradient(135deg, #29B589 0%, #20A07A 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        width: 100% !important;
        padding: 14px !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        letter-spacing: 0.6px !important;
        box-shadow: 0 4px 14px rgba(41,181,137,0.35) !important;
        transition: all 0.25s ease !important;
        margin: 0 !important;
    }
    [data-testid="stButton"] > button:hover {
        background: linear-gradient(135deg, #23A07A 0%, #1A8A68 100%) !important;
        box-shadow: 0 6px 20px rgba(41,181,137,0.45) !important;
        transform: translateY(-1px) !important;
        color: #fff !important;
        border: none !important;
    }
    [data-testid="stButton"] > button:active {
        transform: translateY(0) !important;
        box-shadow: 0 2px 8px rgba(41,181,137,0.3) !important;
    }

    /* ══════════════════════════════════════
       SECONDARY / BACK BUTTONS
    ══════════════════════════════════════ */
    .sec-btn [data-testid="stButton"] > button {
        background: transparent !important;
        color: #29B589 !important;
        border: 1.8px solid #29B589 !important;
        box-shadow: none !important;
        font-size: 14px !important;
        padding: 11px !important;
    }
    .sec-btn [data-testid="stButton"] > button:hover {
        background: rgba(41,181,137,0.06) !important;
        transform: none !important;
        box-shadow: none !important;
    }

    /* ══════════════════════════════════════
       STEP DOTS
    ══════════════════════════════════════ */
    .steps {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        padding: 4px 0 12px;
    }
    .step-dot {
        width: 10px; height: 10px;
        border-radius: 50%;
        background: #e2e8f0;
        transition: all 0.3s;
    }
    .step-dot.on {
        background: #29B589;
        width: 24px;
        border-radius: 5px;
    }

    /* ══════════════════════════════════════
       STRENGTH BAR
    ══════════════════════════════════════ */
    .strength-wrap { padding: 0; }
    .strength-bar-bg {
        height: 5px;
        background: #e2e8f0;
        border-radius: 4px;
        overflow: hidden;
        margin-bottom: 4px;
    }
    .strength-bar-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.4s, background 0.4s;
    }
    .strength-label {
        font-size: 11.5px;
        color: #6b7280;
    }

    /* ══════════════════════════════════════
       ALERTS
    ══════════════════════════════════════ */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
        margin: 0 !important;
        font-size: 13.5px !important;
    }

    /* ══════════════════════════════════════
       BOTTOM NOTE
    ══════════════════════════════════════ */
    .bottom-note {
        text-align: center;
        padding: 18px 0 4px;
        font-size: 13.5px;
        color: rgba(255,255,255,0.85);
    }
    .bottom-note a {
        color: #ffffff;
        font-weight: 700;
        text-decoration: none;
        border-bottom: 1.5px solid rgba(255,255,255,0.5);
        padding-bottom: 1px;
    }

    /* ══════════════════════════════════════
       DIVIDER
    ══════════════════════════════════════ */
    .divider {
        height: 1px;
        background: #f1f5f9;
        margin: 2px 0;
    }

    /* ══════════════════════════════════════
       SUCCESS CARD
    ══════════════════════════════════════ */
    .success-card {
        text-align: center;
        padding: 16px 0 8px;
    }
    .success-icon {
        font-size: 56px;
        line-height: 1;
        margin-bottom: 12px;
    }
    .success-title {
        font-size: 18px;
        font-weight: 700;
        color: #10b981;
        margin-bottom: 6px;
    }
    .success-sub {
        font-size: 13.5px;
        color: #6b7280;
    }

    </style>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ICON BOXES
# ══════════════════════════════════════════════════════════════════════════════
def icon(svg_path: str, color: str = "#29B589"):
    st.markdown(f"""
    <div style="background:{color}; height:48px; width:48px;
                display:flex; align-items:center; justify-content:center;
                border-radius:10px 0 0 10px; flex-shrink:0;">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="white"
             xmlns="http://www.w3.org/2000/svg">
            <path d="{svg_path}"/>
        </svg>
    </div>
    """, unsafe_allow_html=True)

PERSON = ("M12 12c2.7 0 4.8-2.1 4.8-4.8S14.7 2.4 12 2.4 7.2 4.5 "
          "7.2 7.2 9.3 12 12 12zm0 2.4c-3.2 0-9.6 1.6-9.6 4.8v2.4"
          "h19.2v-2.4c0-3.2-6.4-4.8-9.6-4.8z")
LOCK   = ("M18 8h-1V6A5 5 0 0 0 7 6v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0"
          " 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zM12 17a2 2 0 1 1"
          " 0-4 2 2 0 0 1 0 4zm3-9H9V6a3 3 0 0 1 6 0v2z")
CHECK  = "M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"
KEY    = ("M12.65 10A6 6 0 1 0 14 13.65L21 21l-1.5 1.5L18 21l-1.5 "
          "1.5L15 21l1.5-1.5L15 18l2.1-2.1A6 6 0 0 0 12.65 10zM8 "
          "14A4 4 0 1 1 8 6a4 4 0 0 1 0 8z")


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 1 — LOGIN
# ══════════════════════════════════════════════════════════════════════════════
def show_login():
    if "login_attempts" not in st.session_state:
        st.session_state.login_attempts = 0

    # Logout success toast
    if st.session_state.get("logout_message"):
        st.success("✅ Logged out successfully!")
        del st.session_state["logout_message"]

    # ── Card header ────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="card-header" style="background:linear-gradient(135deg,#29B589,#20A07A);">
        <h2>👋 Welcome Back</h2>
        <p>Sign in to your account</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Card body ──────────────────────────────────────────────────────────────
    st.markdown('<div class="card-body">', unsafe_allow_html=True)

    # Email row
    c1, c2 = st.columns([1, 6])
    with c1: icon(PERSON)
    with c2:
        username = st.text_input("u", placeholder="Email or Phone",
                                 label_visibility="hidden", key="lg_user")

    # Password row
    c3, c4 = st.columns([1, 6])
    with c3: icon(LOCK)
    with c4:
        password = st.text_input("p", placeholder="Password",
                                 type="password",
                                 label_visibility="hidden", key="lg_pass")

    # ── Forgot password — pure HTML link + hidden checkbox ─────────────────────
    # We use a query_params trick: clicking sets ?forgot=1 in URL
    # Instead we use a simpler approach: st.markdown link + st.button hidden
    st.markdown("""
    <div class="forgot-link-wrap">
        <a onclick="window.parent.document.querySelector(
            '[data-testid=stCheckbox] input').click()" href="#">
            Forgot password?
        </a>
    </div>
    """, unsafe_allow_html=True)

    # Hidden checkbox that triggers forgot flow when clicked
    forgot_clicked = st.checkbox(
        "fp", value=False,
        key="forgot_trigger",
        label_visibility="hidden"
    )
    if forgot_clicked:
        st.session_state.show_forgot  = True
        st.session_state.forgot_step  = 1
        st.session_state.forgot_trigger = False
        st.rerun()

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Brute force lock
    MAX_ATTEMPTS = 5
    if st.session_state.login_attempts >= MAX_ATTEMPTS:
        st.error("🔒 Too many failed attempts. Please restart the app.")
        st.stop()

    # Login button
    if st.button("Login", use_container_width=True, key="lg_btn"):
        if not username.strip() or not password:
            st.warning("⚠️ Please enter both your email/phone and password.")
        elif check_credentials(username.strip(), password):
            st.session_state.logged_in      = True
            st.session_state.username       = username.strip()
            st.session_state.login_attempts = 0
            st.rerun()
        else:
            st.session_state.login_attempts += 1
            remaining = MAX_ATTEMPTS - st.session_state.login_attempts
            st.error(f"❌ Wrong credentials. {remaining} attempt(s) left.")

    st.markdown('</div>', unsafe_allow_html=True)

    # Bottom note
    st.markdown("""
    <div class="bottom-note">
        Not a member? <a href="#">Signup now</a>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 2 — FORGOT PASSWORD  (3-step)
# ══════════════════════════════════════════════════════════════════════════════
def show_forgot():
    step = st.session_state.get("forgot_step", 1)

    hdr_colors = {
        1: "linear-gradient(135deg,#F59E0B,#D97706)",
        2: "linear-gradient(135deg,#3B82F6,#2563EB)",
        3: "linear-gradient(135deg,#10B981,#059669)",
    }
    hdr_titles = {1: "🔑 Forgot Password", 2: "🔒 Reset Password",  3: "🎉 All Done!"}
    hdr_subs   = {
        1: "Enter your username to get started",
        2: "Create a strong new password",
        3: "Your password has been updated",
    }

    # Header
    st.markdown(f"""
    <div class="card-header" style="background:{hdr_colors[step]};">
        <h2>{hdr_titles[step]}</h2>
        <p>{hdr_subs[step]}</p>
    </div>
    """, unsafe_allow_html=True)

    # Card body
    st.markdown('<div class="card-body">', unsafe_allow_html=True)

    # Step dots
    dots = "".join([
        f'<div class="step-dot {"on" if i == step else ""}"></div>'
        for i in range(1, 4)
    ])
    st.markdown(f'<div class="steps">{dots}</div>', unsafe_allow_html=True)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 1 — enter username
    # ─────────────────────────────────────────────────────────────────────────
    if step == 1:
        c1, c2 = st.columns([1, 6])
        with c1: icon(PERSON, "#F59E0B")
        with c2:
            reset_user = st.text_input(
                "ru", placeholder="Enter your username",
                label_visibility="hidden", key="reset_user"
            )

        if st.button("Continue →", use_container_width=True, key="fp_s1"):
            if not reset_user.strip():
                st.warning("⚠️ Please enter your username.")
            elif not user_exists(reset_user.strip()):
                st.error("❌ Username not found. Please check and try again.")
            else:
                st.session_state.reset_username = reset_user.strip()
                st.session_state.forgot_step    = 2
                st.rerun()

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        st.markdown('<div class="sec-btn">', unsafe_allow_html=True)
        if st.button("← Back to Login", use_container_width=True, key="fp_back1"):
            _clear_forgot()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 2 — new password
    # ─────────────────────────────────────────────────────────────────────────
    elif step == 2:
        ru = st.session_state.get("reset_username", "")
        st.markdown(f"""
        <div style="background:#f0fdf4; border:1.5px solid #bbf7d0;
                    border-radius:8px; padding:10px 14px; font-size:13px;
                    color:#166534; margin-bottom:2px;">
            👤 Resetting password for: <strong>{ru}</strong>
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns([1, 6])
        with c1: icon(LOCK, "#3B82F6")
        with c2:
            new_pass = st.text_input(
                "np", placeholder="New Password",
                type="password",
                label_visibility="hidden", key="new_pass"
            )

        c3, c4 = st.columns([1, 6])
        with c3: icon(CHECK, "#3B82F6")
        with c4:
            confirm_pass = st.text_input(
                "cp", placeholder="Confirm New Password",
                type="password",
                label_visibility="hidden", key="confirm_pass"
            )

        # Password strength bar
        if new_pass:
            score = sum([
                len(new_pass) >= 8,
                any(c.isupper() for c in new_pass),
                any(c.isdigit() for c in new_pass),
                any(c in "!@#$%^&*()" for c in new_pass),
            ])
            s_color = ["#ef4444","#f59e0b","#3b82f6","#10b981"][score - 1] if score else "#e2e8f0"
            s_label = ["Weak 😟","Fair 😐","Good 👍","Strong 💪"][score - 1] if score else ""
            s_width = [25, 50, 75, 100][score - 1] if score else 0
            st.markdown(f"""
            <div class="strength-wrap">
                <div class="strength-bar-bg">
                    <div class="strength-bar-fill"
                         style="width:{s_width}%; background:{s_color};"></div>
                </div>
                <span class="strength-label"
                      style="color:{s_color};">{s_label}</span>
            </div>
            """, unsafe_allow_html=True)

        # Confirm match indicator
        if confirm_pass:
            if new_pass == confirm_pass:
                st.markdown("""
                <span style="font-size:12px; color:#10b981;">
                    ✅ Passwords match
                </span>""", unsafe_allow_html=True)
            else:
                st.markdown("""
                <span style="font-size:12px; color:#ef4444;">
                    ❌ Passwords do not match
                </span>""", unsafe_allow_html=True)

        col_b, col_r = st.columns(2)
        with col_b:
            st.markdown('<div class="sec-btn">', unsafe_allow_html=True)
            if st.button("← Back", key="fp_back2", use_container_width=True):
                st.session_state.forgot_step = 1
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        with col_r:
            if st.button("Reset Password", key="fp_s2",
                         use_container_width=True):
                if not new_pass or not confirm_pass:
                    st.warning("⚠️ Please fill in both fields.")
                elif len(new_pass) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                elif new_pass != confirm_pass:
                    st.error("❌ Passwords do not match.")
                else:
                    if reset_password(ru, new_pass):
                        st.session_state.forgot_step = 3
                        st.rerun()
                    else:
                        st.error("❌ Something went wrong. Please try again.")

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 3 — success
    # ─────────────────────────────────────────────────────────────────────────
    elif step == 3:
        st.markdown("""
        <div class="success-card">
            <div class="success-icon">✅</div>
            <div class="success-title">Password Updated!</div>
            <div class="success-sub">
                You can now log in with your new password.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Go to Login →", use_container_width=True, key="fp_done"):
            _clear_forgot()
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPER — clear forgot state
# ══════════════════════════════════════════════════════════════════════════════
def _clear_forgot():
    for k in ["show_forgot", "forgot_step", "reset_username",
              "new_pass", "confirm_pass", "reset_user", "forgot_trigger"]:
        st.session_state.pop(k, None)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
def login_page():
    migrate_plain_passwords()
    inject_css()

    if st.session_state.get("show_forgot"):
        show_forgot()
    else:
        show_login()