import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu
from database import get_connection
from ollama import chat

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(
    page_title="AI Analytics Assistant",
    page_icon="📊",
    layout="wide"
)

# ----------------------------
# LOGIN SESSION
# ----------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ----------------------------
# LOGIN PAGE
# ----------------------------
if not st.session_state.logged_in:

    st.markdown(
        """
        # 📊 AI Analytics Assistant

        ### Login to Continue
        """
    )

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error("Invalid Username or Password")

    st.stop()

# ----------------------------
# DATABASE
# ----------------------------
try:
    conn = get_connection()

    df = pd.read_sql(
        "SELECT * FROM sales",
        conn
    )

    df["revenue"] = df["quantity"] * df["price"]

except Exception as e:

    st.error(f"Database Error: {e}")
    st.stop()

# ----------------------------
# SIDEBAR
# ----------------------------
with st.sidebar:

    st.title("📊 AI Analytics")

    selected = option_menu(
        menu_title=None,
        options=[
            "Home",
            "Dashboard",
            "Sales Data",
            "Manage Data",
            "Revenue Analysis",
            "Trend Analysis",
            "AI Assistant",
            "Logout"
        ],
        icons=[
            "house",
            "bar-chart",
            "table",
            "pencil-square",
            "graph-up",
            "activity",
            "robot",
            "box-arrow-right"
        ],
        default_index=0
    )
# ----------------------------
# HOME
# ----------------------------

if selected == "Home":

    st.title("🏠 AI Analytics Assistant")

    st.markdown("""
    ## Welcome to AI Analytics Assistant

    This application helps businesses analyze sales data using:

    ✔ MySQL Database

    ✔ Python Analytics

    ✔ Interactive Dashboards

    ✔ Revenue Analysis

    ✔ Trend Analysis

    ✔ Artificial Intelligence (Ollama)

    ✔ Business Insights

    ---

    ### Project Objective

    To help users understand business performance,
    identify trends, monitor revenue, and generate
    AI-powered recommendations from sales data.

    ---

    ### Modules Available

    📊 Dashboard

    View KPIs such as Total Revenue,
    Orders, Top Region and Top Product.

    📁 Sales Data

    Search and explore sales records.

    📈 Revenue Analysis

    Analyze revenue across regions.

    📉 Trend Analysis

    Monitor daily sales performance.

    🤖 AI Assistant

    Ask questions about your business data.

    ---

    Developed using:

    Streamlit + MySQL + Pandas + Plotly + Ollama
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("Modules", "5")
    col2.metric("Database", "MySQL")
    col3.metric("AI Engine", "Llama 3.2")
# ----------------------------
# DASHBOARD
# ----------------------------
elif selected == "Dashboard":

    st.title("📊 Dashboard")

    total_sales = df["revenue"].sum()
    total_orders = len(df)
    top_region = (
        df.groupby("region")["revenue"]
        .sum()
        .idxmax()
    )

    top_product = (
        df.groupby("product_name")["revenue"]
        .sum()
        .idxmax()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Revenue",
        f"₹{total_sales:,.0f}"
    )

    c2.metric(
        "Orders",
        total_orders
    )

    c3.metric(
        "Top Region",
        top_region
    )

    c4.metric(
        "Top Product",
        top_product
    )

# ----------------------------
# SALES DATA
# ----------------------------
elif selected == "Sales Data":

    st.title("📁 Sales Data")

    search = st.text_input(
        "Search Product"
    )

    filtered_df = df

    if search:

        filtered_df = df[
            df["product_name"]
            .str.contains(
                search,
                case=False
            )
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

 # ----------------------------
# MANAGE DATA
# ----------------------------
elif selected == "Manage Data":

    st.title("✏️ Manage Sales Data")

    # Add Record
    st.subheader("➕ Add New Record")

    with st.form("add_record"):

        product_name = st.text_input("Product Name")
        category = st.text_input("Category")
        quantity = st.number_input("Quantity", min_value=1)
        price = st.number_input("Price", min_value=0.0)
        sales_date = st.date_input("Sales Date")
        region = st.text_input("Region")

        add_btn = st.form_submit_button("Add Record")

        if add_btn:

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO sales
                (product_name, category, quantity, price, sales_date, region)
                VALUES (%s,%s,%s,%s,%s,%s)
                """,
                (
                    product_name,
                    category,
                    quantity,
                    price,
                    sales_date,
                    region
                )
            )

            conn.commit()

            st.success("Record Added Successfully")
            st.rerun()

    st.divider()

    # Edit Data
    st.subheader("📝 Edit Records")

    edited_df = st.data_editor(
        df,
        use_container_width=True
    )

    if st.button("Save Changes"):

        cursor = conn.cursor()

        for _, row in edited_df.iterrows():

            cursor.execute(
                """
                UPDATE sales
                SET
                product_name=%s,
                category=%s,
                quantity=%s,
                price=%s,
                sales_date=%s,
                region=%s
                WHERE id=%s
                """,
                (
                    row["product_name"],
                    row["category"],
                    row["quantity"],
                    row["price"],
                    row["sales_date"],
                    row["region"],
                    row["id"]
                )
            )

        conn.commit()

        st.success("Changes Saved Successfully")
        st.rerun()

    st.divider()

    # Delete Record
    st.subheader("🗑 Delete Record")

    delete_id = st.number_input(
        "Enter Record ID",
        min_value=1,
        step=1
    )

    if st.button("Delete Record"):

        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM sales WHERE id=%s",
            (delete_id,)
        )

        conn.commit()

        st.success("Record Deleted Successfully")
        st.rerun()

# ----------------------------
# REVENUE ANALYSIS
# ----------------------------
elif selected == "Revenue Analysis":

    st.title("📈 Revenue Analysis")

    region_sales = (
        df.groupby("region")["revenue"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        region_sales,
        x="region",
        y="revenue",
        title="Revenue by Region"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

elif selected == "Trend Analysis":

    st.title("📉 Trend Analysis")

    daily_sales = (
        df.groupby("sales_date")["revenue"]
        .sum()
        .reset_index()
    )

    fig = px.line(
        daily_sales,
        x="sales_date",
        y="revenue",
        title="Daily Revenue Trend"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ----------------------------
# AI ASSISTANT
# ----------------------------
elif selected == "AI Assistant":

    st.title("🤖 AI Assistant")

    st.info(
        "Ask questions about your sales data or any general topic."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous chat messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # User input
    question = st.chat_input("Ask anything...")

    if question:

        # Show user message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        try:

            dataset = df.head(50).to_string()

            prompt = f"""
            You are a helpful AI assistant.

            If the question is related to sales data,
            analyze the dataset and answer.

            If the question is general knowledge,
            answer normally.

            Dataset:
            {dataset}

            User Question:
            {question}
            """

            response = chat(
                model="llama3.2:1b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            answer = response["message"]["content"]

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

            st.rerun()

        except Exception as e:

            st.error(f"Ollama Error: {e}")

            st.info(
                "Make sure Ollama is running:\n\n"
                "ollama run llama3.2:1b"
            )
# ----------------------------
# LOGOUT
# ----------------------------
elif selected == "Logout":

    st.session_state.logged_in = False
    st.rerun()

conn.close()