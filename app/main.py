import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from src import db
from src.agents import run_agency
from src.predict import predict

SAMPLE = ROOT / "data" / "sample" / "customers_sample.csv"
REQUIRED = ["age", "job", "marital", "education", "default", "housing", "loan",
            "contact", "month", "day_of_week", "campaign", "pdays", "previous",
            "poutcome", "emp.var.rate", "cons.price.idx", "cons.conf.idx",
            "euribor3m", "nr.employed"]

st.set_page_config(page_title="AI Marketing Agency", layout="wide")


@st.cache_resource
def setup():
    db.init_db()
    return True


setup()
st.session_state.setdefault("role", None)
st.session_state.setdefault("user", None)


def login_page():
    st.title("AI Marketing Agency")
    st.caption("A bank marketing agency run by AI employees")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            role = db.login(username, password)
            if role:
                st.session_state.role = role
                st.session_state.user = username
                st.rerun()
            else:
                st.error("Wrong username or password.")


def new_campaign():
    st.header("New campaign")
    brief = st.text_area("Campaign brief", "Promote a 12-month term deposit to new customers")
    n = st.slider("Customers to contact", 10, 200, 50)
    choice = st.radio("Customer file", ["Use sample file", "Upload CSV"], horizontal=True)
    df = None
    if choice == "Use sample file":
        df = pd.read_csv(SAMPLE)
        st.download_button("Download sample file", SAMPLE.read_bytes(), "customers_sample.csv")
    else:
        up = st.file_uploader("CSV file", type="csv")
        if up:
            df = pd.read_csv(up)
            missing = [c for c in REQUIRED if c not in df.columns]
            if missing:
                st.error(f"Missing columns: {missing}")
                df = None
    if df is not None:
        st.write(f"{len(df)} customers loaded")
        if st.button("Start the AI agency", type="primary"):
            with st.spinner("The AI employees are working (about 1 minute)..."):
                result = run_agency(brief, min(n, len(df)), df[REQUIRED])
            db.save_campaign(st.session_state.user, brief, n, result["approved"], result["report"])
            st.session_state.result = result
    if "result" in st.session_state:
        show_result(st.session_state.result)


def show_result(r):
    if r["approved"]:
        st.success("Compliance Officer approved the message.")
    else:
        st.warning("Compliance Officer did not approve after 3 attempts.")
    for name, text in r["log"]:
        with st.expander(name):
            st.write(text)
    sel = r["selected"]
    st.subheader("Selected customers")
    st.bar_chart(sel["probability"].reset_index(drop=True))
    st.dataframe(sel)
    c1, c2 = st.columns(2)
    c1.download_button("Download customers (CSV)", sel.to_csv(index=False), "selected_customers.csv")
    c2.download_button("Download report (Markdown)", r["report"], "campaign_report.md")


def single_prediction():
    st.header("Single customer prediction")
    sample = pd.read_csv(SAMPLE)
    base = sample.mode().iloc[[0]].copy()
    c1, c2 = st.columns(2)
    age = c1.number_input("Age", 18, 100, 40)
    job = c2.selectbox("Job", sorted(sample.job.unique()))
    contact = c1.selectbox("Contact type", sorted(sample.contact.unique()))
    month = c2.selectbox("Month", sorted(sample.month.unique()))
    poutcome = c1.selectbox("Previous campaign outcome", sorted(sample.poutcome.unique()))
    campaign = c2.number_input("Contacts in this campaign", 1, 50, 2)
    before = st.checkbox("Contacted in an earlier campaign")
    if st.button("Predict", type="primary"):
        row = base.copy()
        row["age"], row["job"], row["contact"], row["month"] = age, job, contact, month
        row["poutcome"], row["campaign"] = poutcome, campaign
        row["pdays"] = 3 if before else 999
        p = float(predict(row[REQUIRED])[0])
        st.metric("Probability of subscribing", f"{p:.1%}")
        st.progress(min(p, 1.0))


def my_campaigns(user=None):
    st.header("Campaign history")
    rows = db.list_campaigns(user)
    if not rows:
        st.info("No campaigns yet.")
        return
    st.dataframe(pd.DataFrame(rows).drop(columns=["report"]))
    pick = st.selectbox("Open a report", [f"{r['id']} - {r['brief'][:50]}" for r in rows])
    rep = next(r for r in rows if r["id"] == int(pick.split(" - ")[0]))
    st.markdown(rep["report"])
    st.download_button("Download report", rep["report"], f"campaign_{rep['id']}.md")


def users_page():
    st.header("Users")
    st.dataframe(pd.DataFrame(db.list_users()))
    with st.form("add"):
        u = st.text_input("New username")
        p = st.text_input("Password (min 8 characters)", type="password")
        role = st.selectbox("Role", ["analyst", "admin"])
        if st.form_submit_button("Add user"):
            if u and len(p) >= 8:
                try:
                    db.add_user(u, p, role)
                    st.success("User added.")
                except Exception:
                    st.error("That username already exists.")
            else:
                st.error("Enter a username and a password of 8+ characters.")
    names = [x["username"] for x in db.list_users() if x["username"] not in ("admin", "analyst")]
    if names:
        d = st.selectbox("Delete user", names)
        if st.button("Delete"):
            db.delete_user(d)
            st.rerun()


def model_page():
    st.header("Model results")
    m = json.load(open(ROOT / "models" / "metrics.json"))
    cols = st.columns(len(m))
    for col, (k, v) in zip(cols, m.items()):
        col.metric(k, v)
    st.caption("Random Forest, tested on 20% unseen data. Only about 11% of customers subscribe, "
               "so recall and F1 matter more than accuracy.")


def overview():
    st.header("Overview")
    rows = db.list_campaigns()
    c1, c2, c3 = st.columns(3)
    c1.metric("Campaigns", len(rows))
    c2.metric("Approved", sum(r["approved"] for r in rows))
    c3.metric("Users", len(db.list_users()))


if st.session_state.role is None:
    login_page()
else:
    st.sidebar.write(f"Logged in as **{st.session_state.user}** ({st.session_state.role})")
    if st.sidebar.button("Log out"):
        st.session_state.clear()
        st.rerun()
    if st.session_state.role == "admin":
        page = st.sidebar.radio("Menu", ["Overview", "Users", "All campaigns", "Model"])
        {"Overview": overview, "Users": users_page,
         "All campaigns": my_campaigns, "Model": model_page}[page]()
    else:
        page = st.sidebar.radio("Menu", ["New campaign", "Single prediction", "My campaigns", "Model"])
        if page == "My campaigns":
            my_campaigns(st.session_state.user)
        else:
            {"New campaign": new_campaign, "Single prediction": single_prediction,
             "Model": model_page}[page]()