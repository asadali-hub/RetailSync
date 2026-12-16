
import os
from pymongo import MongoClient
import bcrypt
import streamlit as st
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from utils.styles import apply_styles
from utils.db import fetch_data

load_dotenv()

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RetailSync | Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

ACCENT = "#ef244b"


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def query_data(query, params=None):
    """Run a read-only PostgreSQL query, optionally with safe parameters."""
    return fetch_data(query, params)


def money(value):
    return f"₹{float(value or 0):,.2f}"


def show_error(message, error):
    st.error(message)
    st.code(str(error))


def csv_download(data, filename, label="⬇️ Download CSV"):
    st.download_button(
        label=label,
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        use_container_width=False
    )


def metric_cards(items):
    columns = st.columns(len(items))
    for col, (label, value) in zip(columns, items):
        col.metric(label, value)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False



# --------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------

if not st.session_state.authenticated:

    left, right = st.columns([1.05, 1], gap="large")

    with left:
        st.markdown(
            """
            <div style="padding:65px 25px 30px;">
                <div style="font-size:42px;font-weight:800;">
                    🛒 Retail<span style="color:#ef244b;">Sync</span>
                </div>
                <h1 style="font-size:43px;line-height:1.15;">
                    Retail Analytics<br>&amp; Management
                </h1>
                <p style="color:#aaa;font-size:17px;">
                    A unified platform to manage sales,
                    inventory, customers and gain
                    real-time business insights.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        features = st.columns(4)

        for col, (emoji, name) in zip(
            features,
            [
                ("📊", "Sales"),
                ("📦", "Inventory"),
                ("👥", "Customers"),
                ("📈", "Analytics")
            ]
        ):
            with col:
                st.markdown(
                    f"""
                    <div style="
                        background:#211b22;
                        border:1px solid #42303b;
                        border-radius:12px;
                        padding:18px 5px;
                        text-align:center;
                    ">
                        <div style="font-size:25px;">{emoji}</div>
                        <b>{name}</b>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    with right:
        st.markdown(
            """
            <div style="text-align:center;padding:55px 10px 15px;">
                <div style="font-size:48px;">🛒</div>
                <div style="font-size:36px;font-weight:800;">
                    Retail<span style="color:#ef244b;">Sync</span>
                </div>
                <p style="color:#aaa;">Sign in to your account</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "➜ Login",
                use_container_width=True,
                type="primary"
            )

            
            if submitted:
                stored_username = os.getenv("APP_USERNAME", "")
                stored_hash = os.getenv("APP_PASSWORD_HASH", "")

                password_valid = False

                if stored_hash:
                    try:
                        password_valid = bcrypt.checkpw(
                            password.encode("utf-8"),
                            stored_hash.encode("utf-8")
                        )
                    except ValueError:
                        password_valid = False

                if username == stored_username and password_valid:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Invalid username or password.")



        st.caption("Secure Retail Management Platform")


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

else:

    # SIDEBAR

    st.sidebar.markdown(
        """
        <h2>🛒 Retail<span style="color:#ef244b;">Sync</span></h2>
        """,
        unsafe_allow_html=True
    )

    st.sidebar.caption("HYBRID DATABASE MANAGEMENT")
    st.sidebar.divider()

    page = st.sidebar.radio(
        "NAVIGATION",
        [
            "Overview",
            "Sales Analytics",
            "Inventory",
            "Customers",
            "PostgreSQL",
            "MongoDB",
            "DBA Monitoring"
        ]
    )

    st.sidebar.divider()
    st.sidebar.success("Application Online")
    st.sidebar.caption("RetailSync v1.0")
    from utils.db import get_sharded_mongo_connection

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()


    # ==================================================
    # 1. OVERVIEW
    # ==================================================

    if page == "Overview":

        st.title("📊 RetailSync Overview")
        st.caption("Live business data from PostgreSQL")

        try:
            summary = query_data("""
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(total_amount), 0) AS total_revenue,
                    COALESCE(ROUND(AVG(total_amount), 2), 0)
                        AS average_order_value,
                    COUNT(DISTINCT customer_id) AS total_customers
                FROM orders;
            """)

            inventory = query_data("""
                SELECT
                    COUNT(*) AS total_products,
                    COALESCE(SUM(quantity_available), 0) AS total_stock
                FROM inventory;
            """)

            statuses = query_data("""
                SELECT status, COUNT(*) AS total
                FROM orders
                GROUP BY status
                ORDER BY total DESC;
            """)

            monthly = query_data("""
                SELECT
                    TO_CHAR(DATE_TRUNC('month', created_at), 'Mon YYYY')
                        AS month,
                    SUM(total_amount)::numeric AS revenue,
                    DATE_TRUNC('month', created_at) AS month_date
                FROM orders
                GROUP BY DATE_TRUNC('month', created_at)
                ORDER BY month_date;
            """)

            total_orders = int(summary.iloc[0]["total_orders"])
            revenue = float(summary.iloc[0]["total_revenue"])
            average = float(summary.iloc[0]["average_order_value"])
            customers = int(summary.iloc[0]["total_customers"])
            products = int(inventory.iloc[0]["total_products"])
            stock = int(inventory.iloc[0]["total_stock"])

            st.success("🐘 PostgreSQL Connected")

            metric_cards([
                ("Total Revenue", money(revenue)),
                ("Total Orders", f"{total_orders:,}"),
                ("Customers", f"{customers:,}"),
                ("Products", f"{products:,}")
            ])

            st.divider()

            left, right = st.columns([1.7, 1])

            with left:
                st.subheader("📈 Monthly Revenue")

                if not monthly.empty:
                    fig = px.area(
                        monthly,
                        x="month",
                        y="revenue",
                        markers=True,
                        template="plotly_dark",
                        labels={
                            "month": "Month",
                            "revenue": "Revenue (₹)"
                        }
                    )
                    
                    fig.update_traces(
                        line=dict(
                            color="#ff3158",
                            width=3,
                            shape="spline"
                        ),
                        fillcolor="rgba(239,36,75,0.20)",
                        hovertemplate=(
                            "Month: %{x}<br>"
                            "Revenue: ₹%{y:,.2f}"
                            "<extra></extra>"
                        )
                    )

                    fig.update_layout(
                        height=390,
                        autosize=True,
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="#100b12",
                        font=dict(
                            family="Arial",
                            color="#eee6ee",
                            size=12
                        ),
                        margin=dict(
                            l=20,
                            r=15,
                            t=25,
                            b=35
                        ),
                        hovermode="x unified",
                        hoverlabel=dict(
                            bgcolor="#21121d",
                            bordercolor="#ef244b",
                            font=dict(
                                color="#ffffff",
                                size=13
                            )
                        ),
                        xaxis=dict(
                            title="Month",
                            showgrid=False,
                            zeroline=False,
                            color="#d8cbd5"
                        ),
                        yaxis=dict(
                            title="Revenue (₹)",
                            gridcolor="rgba(255,255,255,0.09)",
                            zerolinecolor="rgba(239,36,75,0.25)",
                            color="#d8cbd5"
                        )
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                        config={"displayModeBar": False}
                    )

                else:
                    st.info("No monthly revenue data.")

            with right:
                st.subheader("📦 Order Status")

                
                if not statuses.empty:
                    fig = px.pie(
                        statuses,
                        names="status",
                        values="total",
                        hole=0.55,
                        template="plotly_dark",
                        color="status",
                        color_discrete_map={
                            "pending": "#ef244b",
                            "shipped": "#c2185b",
                            "delivered": "#8f1748",
                            "cancelled": "#64102f"
                        }
                    )

                    fig.update_traces(
                        textposition="inside",
                        textinfo="label+percent",
                        insidetextorientation="auto",
                        marker=dict(
                            line=dict(
                                color="#171019",
                                width=3
                            )
                        ),
                        hovertemplate=(
                            "%{label}<br>"
                            "Orders: %{value:,}<br>"
                            "Share: %{percent}"
                            "<extra></extra>"
                        )
                    )

                    fig.update_layout(
                        height=390,
                        autosize=True,
                        showlegend=False,
                        margin=dict(
                            l=15,
                            r=15,
                            t=25,
                            b=25
                        ),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(
                            color="#eee6ee",
                            size=12
                        )
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                        config={"displayModeBar": False}
                    )

                else:
                    st.info("No order status data.")

            st.divider()
            st.subheader("💡 Business Insights")

            metric_cards([
                ("Average Order Value", money(average)),
                ("Available Stock", f"{stock:,} units")
            ])

            st.divider()
            st.subheader("🗄️ Database Overview")

            a, b = st.columns(2)

            with a:
                st.markdown("### 🐘 PostgreSQL")
                st.success("Connected")
                st.caption("Live transactional database")

            with b:
                st.markdown("### 🍃 MongoDB")
                st.info("Connection is checked in the MongoDB page.")

            st.caption(
                "Revenue represents total order value, "
                "not necessarily collected payment."
            )

        except Exception as e:
            show_error("Unable to load Overview data.", e)

    # ==================================================
    # 2. SALES ANALYTICS
    # ==================================================

    elif page == "Sales Analytics":

        st.title("📈 Sales Analytics")
        st.caption("Live sales performance from PostgreSQL")

        try:
            summary = query_data("""
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(total_amount), 0) AS total_revenue,
                    COALESCE(ROUND(AVG(total_amount), 2), 0)
                        AS average_order_value
                FROM orders;
            """)

            monthly = query_data("""
                SELECT
                    TO_CHAR(DATE_TRUNC('month', created_at), 'Mon YYYY')
                        AS month,
                    SUM(total_amount)::numeric AS revenue,
                    DATE_TRUNC('month', created_at) AS month_date
                FROM orders
                GROUP BY DATE_TRUNC('month', created_at)
                ORDER BY month_date;
            """)

            statuses = query_data("""
                SELECT
                    status,
                    COUNT(*) AS total_orders,
                    SUM(total_amount)::numeric AS revenue
                FROM orders
                GROUP BY status
                ORDER BY total_orders DESC;
            """)

            payments = query_data("""
                SELECT
                    payment_status,
                    COUNT(*) AS invoices,
                    COALESCE(SUM(amount), 0)::numeric AS amount
                FROM billing
                GROUP BY payment_status
                ORDER BY invoices DESC;
            """)

            products = query_data("""
                SELECT
                    i.product_id,
                    i.product_name,
                    SUM(oi.quantity) AS units_sold,
                    SUM(oi.quantity * oi.unit_price)::numeric
                        AS sales_revenue
                FROM order_items oi
                JOIN inventory i ON i.product_id = oi.product_id
                GROUP BY i.product_id, i.product_name
                ORDER BY units_sold DESC
                LIMIT 10;
            """)

            total_orders = int(summary.iloc[0]["total_orders"])
            revenue = float(summary.iloc[0]["total_revenue"])
            average = float(summary.iloc[0]["average_order_value"])

            st.success("PostgreSQL Connected — Sales data loaded.")

            metric_cards([
                ("Total Revenue", money(revenue)),
                ("Total Orders", f"{total_orders:,}"),
                ("Average Order Value", money(average))
            ])

            st.divider()
            st.subheader("📊 Monthly Revenue")

            if not monthly.empty:
                fig = px.bar(
                    monthly,
                    x="month",
                    y="revenue",
                    text_auto=".2s",
                    template="plotly_dark",
                    labels={
                        "month": "Month",
                        "revenue": "Revenue (₹)"
                    }
                )
                fig.update_traces(marker_color=ACCENT)
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("No monthly sales records.")

            left, right = st.columns(2)

            with left:
                st.subheader("📦 Order Status")
                
                if not statuses.empty:
                    
                    fig = px.pie(
                        statuses,
                        names="status",
                        values="total_orders",
                        hole=0.58,
                        template="plotly_dark",
                        color="status",
                        color_discrete_map={
                            "pending": "#ef244b",
                            "shipped": "#c2185b",
                            "delivered": "#8f1748",
                            "cancelled": "#64102f"
                        }
                    )

                    fig.update_traces(
                        textposition="inside",
                        textinfo="label+percent",
                        insidetextorientation="auto",
                        marker=dict(
                            line=dict(
                                color="#100b12",
                                width=4
                            )
                        ),
                        hovertemplate=(
                            "<b>%{label}</b><br>"
                            "Orders: %{value:,}<br>"
                            "Share: %{percent}"
                            "<extra></extra>"
                        ),
                        textfont=dict(
                            color="#ffffff",
                            size=12
                        ),
                        rotation=90
                    )

                    fig.update_layout(
                        height=380,
                        showlegend=False,
                        margin=dict(
                            l=15,
                            r=15,
                            t=25,
                            b=25
                        ),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(
                            color="#eee6ee",
                            size=12
                        ),
                        hoverlabel=dict(
                            bgcolor="#21121d",
                            bordercolor="#ef244b",
                            font=dict(
                                color="#ffffff",
                                size=13
                            )
                        )
                    )

                
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"displayModeBar": False}
                )

                




            with right:
                st.subheader("💳 Payment Status")
                
                if not payments.empty:
                    fig = px.pie(
                        payments,
                        names="payment_status",
                        values="invoices",
                        hole=0.55,
                        template="plotly_dark",
                        color="payment_status",
                        color_discrete_sequence=["#ef244b", "#c2185b", "#64102f", "#a62d58"]
                    )

                    fig.update_traces(
                        textposition="inside",
                        textinfo="label+percent",
                        insidetextorientation="auto",
                        marker=dict(
                            line=dict(color="#171019", width=3)
                        ),
                        hovertemplate=(
                            "%{label}<br>"
                            "Invoices: %{value:,}<br>"
                            "Share: %{percent}<extra></extra>"
                        )
                    )

                    fig.update_layout(
                        height=380,
                        showlegend=False,
                        margin=dict(l=15, r=15, t=25, b=25),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#eee6ee", size=12)
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                        config={"displayModeBar": False}
                    )


            st.divider()
            st.subheader("🏆 Top 10 Selling Products")
            st.dataframe(
                products,
                width="stretch",
                hide_index=True
            )
            csv_download(
                products,
                "retailsync_top_products.csv",
                "⬇️ Download Top Products CSV"
            )

            st.subheader("💰 Payment Summary")
            st.dataframe(
                payments,
                width="stretch",
                hide_index=True
            )
            csv_download(
                payments,
                "retailsync_payment_summary.csv"
            )

            st.caption(
                "Order revenue and billing amounts are separate measures."
            )

        except Exception as e:
            show_error("Unable to load Sales Analytics.", e)

    # ==================================================
    # 3. INVENTORY
    # ==================================================

    elif page == "Inventory":

        st.title("📦 Inventory Management")
        st.caption("Live inventory data from PostgreSQL")

        try:
            summary = query_data("""
                SELECT
                    COUNT(*) AS total_products,
                    COALESCE(SUM(quantity_available), 0) AS total_stock,
                    COUNT(*) FILTER (
                        WHERE quantity_available <= 10
                    ) AS low_stock,
                    COUNT(*) FILTER (
                        WHERE quantity_available = 0
                    ) AS out_of_stock
                FROM inventory;
            """)

            inventory = query_data("""
                SELECT
                    product_id,
                    product_name,
                    quantity_available,
                    warehouse_location,
                    last_updated
                FROM inventory
                ORDER BY quantity_available ASC;
            """)

            warehouses = query_data("""
                SELECT
                    warehouse_location,
                    COUNT(*) AS total_products,
                    COALESCE(SUM(quantity_available), 0) AS total_stock
                FROM inventory
                GROUP BY warehouse_location
                ORDER BY total_stock DESC;
            """)

            total_products = int(summary.iloc[0]["total_products"])
            stock = int(summary.iloc[0]["total_stock"])
            low_stock = int(summary.iloc[0]["low_stock"])
            out_stock = int(summary.iloc[0]["out_of_stock"])

            st.success("PostgreSQL Connected — Inventory loaded.")

            metric_cards([
                ("Total Products", f"{total_products:,}"),
                ("Available Stock", f"{stock:,}"),
                ("Low Stock Products", f"{low_stock:,}"),
                ("Out of Stock", f"{out_stock:,}")
            ])

            st.divider()
            st.subheader("⚠️ Stock Alerts")

            if out_stock:
                st.error(f"{out_stock} products are out of stock.")
            else:
                st.success("No products are out of stock.")

            if low_stock:
                st.warning(
                    f"{low_stock} products have 10 or fewer units."
                )

            st.caption("Low-stock threshold: 10 units or fewer.")

            st.divider()
            st.subheader("🏬 Warehouse Stock Analysis")

            if not warehouses.empty:
                fig = px.bar(
                    warehouses,
                    x="warehouse_location",
                    y="total_stock",
                    color="warehouse_location",
                    template="plotly_dark",
                    labels={
                        "warehouse_location": "Warehouse",
                        "total_stock": "Available Units"
                    }
                )
                st.plotly_chart(fig, width="stretch")

                st.dataframe(
                    warehouses,
                    width="stretch",
                    hide_index=True
                )

            st.divider()
            st.subheader("🔎 Search Inventory")

            search = st.text_input(
                "Search by product name or ID",
                placeholder="Enter product name or ID"
            )

            filtered = inventory.copy()

            if search:
                mask = (
                    filtered["product_name"].astype(str).str.contains(
                        search, case=False, na=False
                    )
                    |
                    filtered["product_id"].astype(str).str.contains(
                        search, case=False, na=False
                    )
                )
                filtered = filtered[mask]

            st.caption(f"Showing {len(filtered)} products")

            st.dataframe(
                filtered,
                width="stretch",
                hide_index=True
            )

            csv_download(
                filtered,
                "retailsync_inventory.csv",
                "⬇️ Download Inventory CSV"
            )

        except Exception as e:
            show_error("Unable to load Inventory data.", e)

    # ==================================================
    # 4. CUSTOMERS
    # ==================================================

    elif page == "Customers":

        st.title("👥 Customer Analytics")
        st.caption("Customer insights calculated from order history")

        try:
            summary = query_data("""
                SELECT
                    COUNT(DISTINCT customer_id) AS total_customers,
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(total_amount), 0) AS total_revenue,
                    COALESCE(AVG(total_amount), 0) AS average_order_value
                FROM orders;
            """)

            customer_summary = query_data("""
                SELECT
                    customer_id,
                    COUNT(*) AS total_orders,
                    SUM(total_amount)::numeric AS total_spent,
                    AVG(total_amount)::numeric AS average_order_value,
                    MIN(created_at) AS first_order,
                    MAX(created_at) AS last_order
                FROM orders
                GROUP BY customer_id
                ORDER BY total_spent DESC;
            """)

            repeat = int(
                (customer_summary["total_orders"] > 1).sum()
            )

            total_customers = int(
                summary.iloc[0]["total_customers"]
            )

            revenue = float(summary.iloc[0]["total_revenue"])

            average_order = float(
                summary.iloc[0]["average_order_value"]
            )

            repeat_percent = (
                repeat / total_customers * 100
                if total_customers else 0
            )

            st.success("Customer analytics loaded from PostgreSQL.")

            metric_cards([
                ("Unique Customers", f"{total_customers:,}"),
                ("Repeat Customers", f"{repeat:,}"),
                ("Repeat Customer Rate", f"{repeat_percent:.1f}%"),
                ("Total Order Revenue", money(revenue))
            ])

            st.divider()

            left, right = st.columns(2)

            with left:
                st.subheader("🛍️ Customer Type")

                customer_types = pd.DataFrame({
                    "Customer Type": ["Repeat", "Single Order"],
                    "Customers": [
                        repeat,
                        total_customers - repeat
                    ]
                })

                fig = px.pie(
                    customer_types,
                    names="Customer Type",
                    values="Customers",
                    hole=0.5,
                    template="plotly_dark"
                )

                st.plotly_chart(fig, width="stretch")

            with right:
                st.subheader("💰 Average Order Value")
                st.metric(
                    "Average Order Value",
                    money(average_order)
                )

                st.metric(
                    "Average Revenue per Customer",
                    money(
                        revenue / total_customers
                        if total_customers else 0
                    )
                )

            st.divider()
            st.subheader("🏆 Top 10 Customers by Spending")

            top_customers = customer_summary.head(10)

            st.dataframe(
                top_customers,
                width="stretch",
                hide_index=True
            )

            st.divider()
            st.subheader("🔎 Customer Search")

            customer_id = st.text_input(
                "Enter Customer ID",
                placeholder="Search customer ID"
            )

            if customer_id:
                customer_orders = query_data(
                    """
                    SELECT
                        order_id,
                        customer_id,
                        status,
                        total_amount,
                        created_at
                    FROM orders
                    WHERE customer_id::text = %s
                    ORDER BY created_at DESC;
                    """,
                    (customer_id.strip(),)
                )

                if customer_orders.empty:
                    st.warning("No matching customer orders found.")
                else:
                    st.dataframe(
                        customer_orders,
                        width="stretch",
                        hide_index=True
                    )

                    csv_download(
                        customer_orders,
                        "customer_order_history.csv"
                    )

            st.divider()
            st.subheader("All Customer Summaries")

            st.dataframe(
                customer_summary,
                width="stretch",
                hide_index=True
            )

            csv_download(
                customer_summary,
                "retailsync_customers.csv",
                "⬇️ Download Customer Report"
            )

            st.caption(
                "Customer records are derived from orders.customer_id. "
                "No separate customers table is assumed."
            )

        except Exception as e:
            show_error("Unable to load Customer Analytics.", e)

    # ==================================================
    # 5. POSTGRESQL
    # ==================================================

    elif page == "PostgreSQL":

        st.title("🐘 PostgreSQL Management")
        st.caption("Database information and read-only monitoring")

        try:
            info = query_data("""
                SELECT
                    current_database() AS database_name,
                    current_user AS database_user,
                    version() AS version,
                    pg_postmaster_start_time() AS server_started;
            """)

            st.success("PostgreSQL Connected")

            st.subheader("Database Information")

            st.dataframe(
                info,
                width="stretch",
                hide_index=True
            )

            table_data = query_data("""
                SELECT
                    table_schema,
                    table_name
                FROM information_schema.tables
                WHERE table_schema NOT IN (
                    'pg_catalog',
                    'information_schema'
                )
                AND table_type = 'BASE TABLE'
                ORDER BY table_schema, table_name;
            """)

            st.divider()
            st.subheader("📋 Database Tables")

            st.dataframe(
                table_data,
                width="stretch",
                hide_index=True
            )

            st.metric("Number of Tables", len(table_data))

            st.divider()
            st.subheader("📊 Table Row Statistics")

            table_stats = query_data("""
                SELECT
                    schemaname,
                    relname AS table_name,
                    n_live_tup AS estimated_live_rows,
                    n_dead_tup AS estimated_dead_rows,
                    last_analyze,
                    last_autoanalyze
                FROM pg_stat_user_tables
                ORDER BY n_live_tup DESC;
            """)

            st.dataframe(
                table_stats,
                width="stretch",
                hide_index=True
            )

        except Exception as e:
            show_error("Unable to read PostgreSQL information.", e)

    # ==================================================
    # 6. MONGODB
    # ==================================================

    
    elif page == "MongoDB":

        import pandas as pd
        import plotly.express as px
        from pymongo import MongoClient

        st.title("🍃 MongoDB Analytics")
        st.caption("Live analytics from the retailsync_analytics database")

        mongo_uri = os.getenv("MONGODB_URI")

        if not mongo_uri:
            st.error("MONGODB_URI is missing from your .env file.")
            st.stop()

        client = None

        try:
            client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=5000
            )

            client.admin.command("ping")

            database = client["retailsync_analytics"]

            products = list(
                database["product_analytics"]
                .find({}, {"_id": 0})
                .sort("product_id", 1)
            )

            customers = list(
                database["customer_activity"]
                .find({}, {"_id": 0})
                .sort("customer_id", 1)
            )

            reviews_count = database["product_reviews"].count_documents({})
            metadata = database["sync_metadata"].find_one({"_id": "postgres_sync"})

            st.subheader("PostgreSQL → MongoDB Sync Monitoring")

            if metadata:
                sync_time = metadata.get("last_sync", "Not available")
                sync_status = metadata.get("status", "Unknown")
                products_synced = metadata.get("products_synced", 0)
                customers_synced = metadata.get("customers_synced", 0)

                st.caption(f"Last Sync: {sync_time}")

                col1, col2, col3 = st.columns(3)

                col1.metric("Sync Status", sync_status.upper())
                col2.metric("Products Synced", products_synced)
                col3.metric("Customers Synced", customers_synced)

                st.info("Automatic sync interval: Every 15 minutes")
            else:
                st.warning("Sync metadata not found.")
                

            st.success("MongoDB Connected — Analytics data loaded successfully.")

            st.caption("Database: retailsync_analytics")

            # Convert MongoDB documents into DataFrames
            product_df = pd.DataFrame(products)
            customer_df = pd.DataFrame(customers)

            # -------------------------------
            # DATA PREPARATION
            # -------------------------------

            if not product_df.empty:
                for column in [
                    "quantity_available",
                    "units_sold",
                    "sales_revenue"
                ]:
                    if column in product_df.columns:
                        product_df[column] = pd.to_numeric(
                            product_df[column],
                            errors="coerce"
                        ).fillna(0)

            if not customer_df.empty:
                for column in [
                    "total_orders",
                    "total_spent",
                    "average_order_value"
                ]:
                    if column in customer_df.columns:
                        customer_df[column] = pd.to_numeric(
                            customer_df[column],
                            errors="coerce"
                        ).fillna(0)

            # -------------------------------
            # DATABASE SUMMARY
            # -------------------------------

            st.subheader("📊 MongoDB Overview")

            col1, col2, col3, col4 = st.columns(4)

            total_products = len(products)
            total_customers = len(customers)

            total_stock = (
                int(product_df["quantity_available"].sum())
                if not product_df.empty
                and "quantity_available" in product_df.columns
                else 0
            )

            total_sales = (
                float(product_df["sales_revenue"].sum())
                if not product_df.empty
                and "sales_revenue" in product_df.columns
                else 0
            )

            col1.metric("Total Products", f"{total_products:,}")
            col2.metric("Total Customers", f"{total_customers:,}")
            col3.metric("Available Stock", f"{total_stock:,}")
            col4.metric("Product Sales Revenue", f"₹{total_sales:,.2f}")

            st.divider()

            # -------------------------------
            # SYNC STATUS
            # -------------------------------

            st.subheader("🔄 PostgreSQL → MongoDB Sync Status")

            if metadata:

                sync_col1, sync_col2, sync_col3 = st.columns(3)

                sync_col1.metric(
                    "Sync Status",
                    str(metadata.get("status", "Unknown")).upper()
                )

                sync_col2.metric(
                    "Products Synced",
                    f"{metadata.get('products_synced', 0):,}"
                )

                sync_col3.metric(
                    "Customers Synced",
                    f"{metadata.get('customers_synced', 0):,}"
                )

                if metadata.get("status") == "success":
                    st.success("Last recorded synchronization completed successfully.")
                else:
                    st.warning("The last recorded synchronization was not successful.")

            else:
                st.warning("No PostgreSQL synchronization metadata found.")

            st.divider()

            # -------------------------------
            # PRODUCT ANALYTICS
            # -------------------------------

            st.subheader("📦 Product Analytics")

            if not product_df.empty:

                product_col1, product_col2 = st.columns(2)

                with product_col1:

                    st.markdown("#### Top 10 Selling Products")

                    if {"units_sold", "product_name"}.issubset(product_df.columns):

                        top_products = product_df.nlargest(
                            10,
                            "units_sold"
                        )

                        fig = px.bar(
                            top_products.sort_values("units_sold"),
                            x="units_sold",
                            y="product_name",
                            orientation="h",
                            title="Products by Units Sold",
                            template="plotly_dark",
                            labels={
                                "units_sold": "Units Sold",
                                "product_name": "Product"
                            }
                        )
                        fig.update_traces(marker_color=ACCENT)
                        fig.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#eee6ee")
                        )
                        st.plotly_chart(fig, width="stretch")

                with product_col2:

                    st.markdown("#### Warehouse Stock Distribution")

                    if {
                        "warehouse_location",
                        "quantity_available"
                    }.issubset(product_df.columns):

                        warehouse_df = (
                            product_df
                            .groupby("warehouse_location", as_index=False)
                            ["quantity_available"]
                            .sum()
                        )

                        fig = px.pie(
                            warehouse_df,
                            names="warehouse_location",
                            values="quantity_available",
                            hole=0.55,
                            title="Available Stock by Warehouse",
                            template="plotly_dark"
                        )
                        fig.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#eee6ee")
                        )
                        st.plotly_chart(fig, width="stretch")

                st.markdown("#### Complete Product Analytics Table")

                st.dataframe(
                    product_df,
                    width="stretch",
                    hide_index=True
                )

                st.download_button(
                    "⬇️ Download Product Analytics CSV",
                    product_df.to_csv(index=False),
                    file_name="retailsync_product_analytics.csv",
                    mime="text/csv"
                )

            else:
                st.info("No product analytics records found in MongoDB.")

            st.divider()

            # -------------------------------
            # CUSTOMER ANALYTICS
            # -------------------------------

            st.subheader("👥 Customer Analytics")

            if not customer_df.empty:

                customer_col1, customer_col2 = st.columns(2)

                with customer_col1:

                    st.markdown("#### Top 10 Customers by Spending")

                    if {"total_spent", "customer_id"}.issubset(customer_df.columns):

                        top_customers = customer_df.nlargest(
                            10,
                            "total_spent"
                        )

                        fig = px.bar(
                            top_customers.sort_values("total_spent"),
                            x="total_spent",
                            y="customer_id",
                            orientation="h",
                            title="Customer Spending",
                            labels={
                                "total_spent": "Total Spending (₹)",
                                "customer_id": "Customer"
                            }
                        )

                        st.plotly_chart(fig, width="stretch")

                with customer_col2:

                    st.markdown("#### Customer Order Distribution")

                    if "total_orders" in customer_df.columns:

                        order_groups = (
                            customer_df
                            .groupby("total_orders")
                            .size()
                            .reset_index(name="customer_count")
                        )

                        fig = px.bar(
                            order_groups,
                            x="total_orders",
                            y="customer_count",
                            title="Customers by Number of Orders",
                            labels={
                                "total_orders": "Number of Orders",
                                "customer_count": "Customers"
                            }
                        )

                        st.plotly_chart(fig, width="stretch")

                st.markdown("#### Complete Customer Activity Table")

                st.dataframe(
                    customer_df,
                    width="stretch",
                    hide_index=True
                )

                st.download_button(
                    "⬇️ Download Customer Analytics CSV",
                    customer_df.to_csv(index=False),
                    file_name="retailsync_customer_analytics.csv",
                    mime="text/csv"
                )

            else:
                st.info("No customer activity records found in MongoDB.")

            st.divider()

            # -------------------------------
            # PRODUCT REVIEWS
            # -------------------------------

            st.subheader("⭐ Product Reviews")

            st.metric("Total Review Records", f"{reviews_count:,}")

            if reviews_count > 0:

                review_documents = list(
                    database["product_reviews"]
                    .find({}, {"_id": 0})
                    .limit(100)
                )

                st.dataframe(
                    pd.DataFrame(review_documents),
                    width="stretch",
                    hide_index=True
                )

            else:
                st.info(
                    "The product_reviews collection is currently empty. "
                    "Review analytics will appear when review records are added."
                )

            st.divider()

            st.caption(
                "All displayed product and customer analytics are read from "
                "MongoDB. PostgreSQL remains the transactional source database."
            )

        except Exception as e:

            st.error("MongoDB connection or analytics loading failed.")
            st.exception(e)

        finally:

            if client is not None:
                client.close()


    # ==================================================
    # 7. DBA MONITORING
    # ==================================================

    elif page == "DBA Monitoring":

        st.title("⚡ DBA Monitoring")
        st.caption("PostgreSQL performance and health monitoring")

        st.divider()
        st.subheader("PostgreSQL Streaming Replication")

        try:
                replication = query_data("""
                    SELECT
                        application_name,
                        client_addr::text AS standby_address,
                        state,
                        sync_state, 
                        write_lag,
                        flush_lag,
                        replay_lag,
                        pg_size_pretty(
                            GREATEST(
                                pg_wal_lsn_diff(
                                    pg_current_wal_lsn(),
                                    replay_lsn
                                ), 0
                            )::bigint
                        ) AS replication_lag,

                    COALESCE(EXTRACT(EPOCH FROM write_lag) * 1000, 0)
                        AS write_lag_ms,
                    COALESCE(EXTRACT(EPOCH FROM flush_lag) * 1000, 0)
                        AS flush_lag_ms,
                    COALESCE(EXTRACT(EPOCH FROM replay_lag) * 1000, 0)
                        AS replay_lag_ms,

                        sent_lsn::text AS sent_lsn,
                        replay_lsn::text AS replay_lsn
                    FROM pg_stat_replication;
                """)
                
                if replication.empty:
                    status = "NO STANDBY"
                    replica = {}
                    st.warning("No active streaming replica available.")
                else:
                    replica = replication.iloc[0]

                    status = (
                        "CONNECTED"
                        if replica.get("state", "") == "streaming"
                        else "NOT STREAMING"
                    )

                    if status == "CONNECTED":
                        st.success("Standby replication connection detected")
                    else:
                        st.warning("Standby detected but replication is not streaming.")

                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Replication Status", status)
                col2.metric("Standby Address", replica.get("standby_address", "N/A"))
                col3.metric(
                    "Replication Mode",
                    str(replica.get("sync_state", "N/A")).upper()
                )
                col4.metric(
                    "Replication Lag",
                    replica.get("replication_lag", "N/A")
                )

                st.markdown("#### Replication Acknowledgement Delays")

                col5, col6, col7 = st.columns(3)

                col5.metric("Write Lag", f'{replica.get("write_lag_ms", 0):.2f} ms')
                col6.metric("Flush Lag", f'{replica.get("flush_lag_ms", 0):.2f} ms')
                col7.metric("Replay Lag", f'{replica.get("replay_lag_ms", 0):.2f} ms')

                st.caption(
                    f"Application: {replica.get('application_name', 'N/A')} | "
                    f"Sent LSN: {replica.get('sent_lsn', 'N/A')} | "
                    f"Replay LSN: {replica.get('replay_lsn', 'N/A')}"
                )



        except Exception as replication_error:
                st.warning(
                    f"Replication monitoring unavailable: {replication_error}"
                )

        # ==========================================
        # STREAMING REPLICATION LAG HISTORY
        # ==========================================

        st.divider()
        st.subheader("📈 Streaming Replication Lag Over Time")

        
        try:
            lag_sample = query_data("""
                SELECT
                    COUNT(*) AS streaming_replicas,
                    COALESCE(
                        SUM(
                            GREATEST(
                                COALESCE(
                                    pg_wal_lsn_diff(
                                        pg_current_wal_lsn(),
                                        replay_lsn
                                    ),
                                    0
                                ),
                                0
                            )
                        ),
                        0
                    )::bigint AS replication_lag_bytes
                FROM pg_stat_replication
                WHERE state = 'streaming';
            """)

            streaming_replicas = int(
                lag_sample.iloc[0]["streaming_replicas"]
            )

            if streaming_replicas > 0:
                if "replication_lag_history" not in st.session_state:
                    st.session_state.replication_lag_history = []

                st.session_state.replication_lag_history.append({
                    "Time": pd.Timestamp.now(),
                    "Replication Lag (bytes)": int(
                        lag_sample.iloc[0]["replication_lag_bytes"]
                    )
                })

                st.session_state.replication_lag_history = (
                    st.session_state.replication_lag_history[-60:]
                )

                lag_history_df = pd.DataFrame(
                    st.session_state.replication_lag_history
                )

                st.line_chart(
                    lag_history_df.set_index("Time"),
                    y="Replication Lag (bytes)",
                    width="stretch"
                )

                st.caption(
                    f"Tracking {streaming_replicas} streaming replica(s). "
                    "Lag represents the combined replay lag across replicas. "
                    "Up to 60 samples are retained in the current session."
                )
            else:
                st.info("No active streaming replica available.")

        except Exception as lag_error:
            st.warning(
                f"Replication lag history unavailable: {lag_error}"
            )



        try:
            activity = query_data("""
                SELECT
                    COUNT(*) AS total_connections,
                    COUNT(*) FILTER (
                        WHERE state = 'active'
                    ) AS active_connections,
                    COUNT(*) FILTER (
                        WHERE state = 'idle'
                    ) AS idle_connections,
                    COUNT(*) FILTER (
                        WHERE state = 'idle in transaction'
                    ) AS idle_in_transaction,
                    COUNT(*) FILTER (
                        WHERE wait_event_type IS NOT NULL
                    ) AS waiting_connections,
                    (
                        SELECT setting::int
                        FROM pg_settings
                        WHERE name = 'max_connections'
                    ) AS max_connections
                FROM pg_stat_activity;
            """)

            connections = activity.iloc[0]

            total = int(connections["total_connections"])
            max_conn = int(connections["max_connections"])
            usage = (total / max_conn * 100) if max_conn else 0

            metric_cards([
                ("Total Connections", f"{total:,}"),
                ("Active Connections", f"{int(connections['active_connections']):,}"),
                ("Idle Connections", f"{int(connections['idle_connections']):,}"),
                ("Connection Usage", f"{usage:.1f}%"),
                ("Idle in Transaction", f"{int(connections['idle_in_transaction']):,}"),
                ("Waiting Connections", f"{int(connections['waiting_connections']):,}")
            ])

            st.divider()
            st.subheader("🔌 Current Database Sessions")

            sessions = query_data("""
                SELECT
                    pid,
                    usename,
                    application_name,
                    client_addr,
                    state,
                    wait_event_type,
                    wait_event,
                    query_start,
                    ROUND(
                        EXTRACT(EPOCH FROM (NOW() - query_start))::numeric,
                        2
                    ) AS query_duration_seconds,
                    xact_start,
                    ROUND(
                        EXTRACT(EPOCH FROM (NOW() - xact_start))::numeric,
                        2
                    ) AS transaction_duration_seconds,
                    pg_blocking_pids(pid) AS blocking_pids,
                    LEFT(query, 180) AS query_preview
                FROM pg_stat_activity
                WHERE datname = current_database()
                  AND pid <> pg_backend_pid()
                ORDER BY query_start ASC NULLS LAST
                LIMIT 30;
            """)

            st.dataframe(
                sessions,
                width="stretch",
                hide_index=True
            )

        except Exception as e:
            show_error("Unable to load database sessions.", e)

        st.divider()
        st.subheader("📊 Table Activity")

        try:
            table_activity = query_data("""
                SELECT
                    schemaname,
                    relname AS table_name,
                    seq_scan,
                    idx_scan,
                    CASE
                        WHEN (seq_scan + COALESCE(idx_scan, 0)) > 0
                        THEN ROUND(
                            100.0 * seq_scan /
                            (seq_scan + COALESCE(idx_scan, 0)), 2
                        )
                        ELSE 0
                    END AS sequential_scan_percent,
                    n_live_tup,
                    n_dead_tup,
                    n_mod_since_analyze,
                    n_tup_ins AS rows_inserted,
                    n_tup_upd AS rows_updated,
                    n_tup_del AS rows_deleted,
                    last_vacuum,
                    last_autovacuum,
                    last_analyze,
                    last_autoanalyze
                FROM pg_stat_user_tables
                ORDER BY seq_scan DESC;
            """)

            st.dataframe(
                table_activity,
                width="stretch",
                hide_index=True
            )

        except Exception as e:
            st.warning(f"Table activity unavailable: {e}")

        st.divider()
        st.subheader("📑 Index Information")

        try:
            indexes = query_data("""
                SELECT
                    schemaname,
                    tablename,
                    indexname,
                    indexdef
                FROM pg_indexes
                WHERE schemaname = 'public'
                ORDER BY tablename, indexname;
            """)

            st.dataframe(
                indexes,
                width="stretch",
                hide_index=True
            )

        except Exception as e:
            st.warning(f"Index information unavailable: {e}")
            st.divider()
            st.subheader("🧠 PostgreSQL Index Advisor")
            try:
                index_candidates = query_data("""
                    SELECT
                        schemaname,
                        relname AS table_name,
                        seq_scan,
                        idx_scan,
                        n_live_tup,
                        CASE
                            WHEN seq_scan > idx_scan
                                AND seq_scan > 100
                                AND n_live_tup > 1000
                            THEN 'HIGH'
                            WHEN seq_scan > idx_scan
                                AND seq_scan > 20
                            THEN 'MEDIUM'
                            ELSE 'LOW'
                        END AS recommendation_priority,
                        CASE
                            WHEN seq_scan > idx_scan
                                AND seq_scan > 100
                                AND n_live_tup > 1000
                            THEN 'Review frequently scanned table for indexing'
                            WHEN seq_scan > idx_scan
                                AND seq_scan > 20
                            THEN 'Review query filters and existing indexes'
                            ELSE 'No immediate recommendation'
                        END AS recommendation
                    FROM pg_stat_user_tables
                    ORDER BY seq_scan DESC
                    LIMIT 20;
                """)

                if index_candidates.empty:
                    st.info("No index candidates found.")
                else:
                    st.dataframe(
                        index_candidates,
                        width="stretch",
                        hide_index=True
                    )

            except Exception as e:
                st.warning(f"Index Advisor unavailable: {e}")
        st.divider()
        st.subheader("🐢 Slow Query Statistics")

        try:
            slow_queries = query_data("""
                SELECT
                    calls,
                    ROUND(total_exec_time::numeric, 2)
                        AS total_exec_ms,
                    ROUND(mean_exec_time::numeric, 2)
                        AS average_exec_ms,
                    ROUND(max_exec_time::numeric, 2)
                        AS max_exec_ms,
                    rows,
                    LEFT(query, 250) AS query_text
                FROM pg_stat_statements
                WHERE mean_exec_time >= 100
                ORDER BY total_exec_time DESC
                LIMIT 10;
            """)

            if slow_queries.empty:
                st.info("No slow queries found above 100 ms.")
            else:
                search_query = st.text_input(
                    "🔎 Search Slow Queries",
                    placeholder="Search query text..."
                )

                filtered_queries = slow_queries

                if search_query:
                    filtered_queries = slow_queries[
                        slow_queries["query_text"].str.contains(
                            search_query,
                            case=False,
                            na=False
                        )
                    ]

                st.caption(
                    f"Showing {len(filtered_queries)} of "
                    f"{len(slow_queries)} slow queries"
                )

                st.dataframe(
                    filtered_queries,
                    width="stretch",
                    hide_index=True
                )

        except Exception as e:
            st.warning(
                "pg_stat_statements is unavailable or permission "
                f"is insufficient: {e}"
            )

        st.caption(
            "Monitoring uses PostgreSQL statistics views. "
            "No queries are cancelled and no database settings are changed."
        )
        
        # ==========================================
        # MONGODB SHARDED CLUSTER MONITORING
        # ==========================================

        st.divider()
        st.subheader("🍃 MongoDB Sharded Cluster Monitoring")
        st.caption("Local demonstration cluster | Mongos: 127.0.0.1:27021")

        try:
            from utils.db import get_sharded_mongo_connection

            mongo_client = get_sharded_mongo_connection()
                      # MongoDB Mongos Router Monitoring
            import subprocess

            ps_result = subprocess.run(
                  ["ps", "-axo", "pid=,rss=,args="],
                  capture_output=True,
                  text=True,
                  check=True
              )

            router_process = None

            for line in ps_result.stdout.splitlines():
                  parts = line.strip().split(maxsplit=2)

                  if len(parts) < 3:
                      continue

                  process_args = parts[2]

                  if (
                      "mongos" in process_args
                      and (
                          "--port 27021" in process_args
                          or "--port=27021" in process_args
                      )
                  ):
                      router_process = parts
                      break

            if router_process:
                  router_pid = int(router_process[0])
                  router_memory_mb = int(router_process[1]) / 1024

                  server_status = mongo_client.admin.command(
                      "serverStatus"
                  )

                  uptime_seconds = server_status.get("uptime", 0)
                  current_connections = server_status.get(
                      "connections", {}
                  ).get("current", 0)

                  col1, col2, col3 = st.columns(3)

                  col1.metric("Router Status", "RUNNING")
                  col2.metric(
                      "Router Memory",
                      f"{router_memory_mb:.2f} MB"
                  )
                  col3.metric(
                      "Router Connections",
                      current_connections
                  )

                  st.caption(
                      f"Mongos PID: {router_pid} | "
                      f"Uptime: {uptime_seconds / 3600:.2f} hours"
                  )
            else:
                  st.warning(
                      "Mongos process on port 27021 was not found."
                  )

            try:
                cluster_status = mongo_client.admin.command("listShards")
                shards = cluster_status.get("shards", [])

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Cluster Status", "CONNECTED")

                with col2:
                    st.metric("Total Shards", len(shards))

                with col3:
                    st.metric("Mongos Port", "27021")

                st.markdown("#### Shard Details")

                shard_rows = [
                    {
                        "Shard Name": shard.get("_id", "Unknown"),
                        "Host": shard.get("host", "Unknown"),
                        "Status": "REGISTERED"
                    }
                    for shard in shards
                ]

                if shard_rows:
                    st.dataframe(
                        pd.DataFrame(shard_rows),
                        width="stretch",
                        hide_index=True
                    )
                else:
                    st.info("No shards registered.")

                st.markdown("#### Sharded Collection Statistics")

                sharding_db = mongo_client["retailsync_sharding_test"]
                orders_collection = sharding_db["orders_test"]

                document_count = orders_collection.count_documents({})
                    
                collection_uuid = sharding_db.command(
                                "listCollections",
                                filter={"name": "orders_test"}
                            )["cursor"]["firstBatch"][0]["info"]["uuid"]
                chunk_info = mongo_client.config.chunks.count_documents({
                                "uuid": collection_uuid
                            })

                chunk_distribution = list(
                                mongo_client.config.chunks.aggregate([
                                    {"$match": {"uuid": collection_uuid}},
                                    {
                                        "$group": {
                                            "_id": "$shard",
                                            "chunk_count": {"$sum": 1}
                                        }
                                    },
                                    {"$sort": {"_id": 1}}
                                ])
                            )



                col4, col5 = st.columns(2)

                with col4:
                    st.metric("Test Documents", document_count)

                with col5:
                    st.metric("Total Chunks", chunk_info)

                    st.markdown("#### Chunks Per Shard")

                    if chunk_distribution:
                        chunk_rows = [
                            {
                                "Shard": item["_id"],
                                "Chunk Count": item["chunk_count"]
                            }
                            for item in chunk_distribution
                        ]

                        st.dataframe(
                            pd.DataFrame(chunk_rows),
                            width="stretch",
                            hide_index=True
                        )
                    else:
                        st.info("No chunk distribution available.")


                st.markdown("#### Shard Distribution")
                balance_col, status_col = st.columns([1, 3])

                with balance_col:
                    if st.button(
                        "⚖️ Balance Shards",
                        key="balance_mongodb_shards"
                    ):
                        try:
                            mongo_client.admin.command(
                                {"balancerStart": 1}
                            )
                            st.success(
                                "MongoDB automatic balancer started successfully!"
                            )
                        except Exception as balance_error:
                            st.error(
                                f"Balancer operation failed: {balance_error}"
                            )

                
                distribution = list(
                    orders_collection.aggregate([
                        {
                            "$collStats": {
                                "count": {}
                            }
                        }
                    ])
                )

                distribution_rows = [
                    {
                        "Shard": item.get("shard", "Unknown"),
                        "Document Count": item.get("count", 0)
                    }
                    for item in distribution
                ]

                if distribution_rows:
                    distribution_df = pd.DataFrame(distribution_rows)

                    total_documents = distribution_df["Document Count"].sum()
                    total_shards = len(distribution_df)

                    distribution_df["Distribution %"] = (
                        distribution_df["Document Count"] / total_documents * 100
                        if total_documents > 0 else 0
                    )

                    ideal_percentage = 100 / total_shards

                    distribution_df["Ideal Distribution %"] = ideal_percentage

                    distribution_df["Deviation %"] = (
                        distribution_df["Distribution %"] - ideal_percentage
                    ).round(2)

                    st.dataframe(
                        distribution_df,
                        width="stretch",
                        hide_index=True
                    )

                    st.markdown("#### Shard Distribution Chart")

                    chart_data = distribution_df.set_index("Shard")[
                        ["Document Count"]
                    ]

                    st.bar_chart(
                        chart_data,
                        width="stretch"
                    )

                    if total_documents > 0:
                        max_deviation = distribution_df["Deviation %"].abs().max()

                        if max_deviation > 10:
                            st.warning(
                                "Shard distribution imbalance detected. "
                                "Review shard key and data distribution."
                            )
                        else:
                            st.success(
                                "Shard distribution is relatively balanced."
                            )

                    st.caption(
                        f"Total documents: {total_documents} | "
                        f"Ideal distribution: {ideal_percentage:.2f}% "
                        "per shard. Deviation is measured in percentage points."
                    )

                else:
                    st.info("No shard distribution available.")


            finally:
                mongo_client.close()

        except Exception as mongo_error:
            st.warning(
                f"MongoDB sharded cluster monitoring unavailable: {mongo_error}"
            )

        st.caption(
            "Read-only monitoring of the isolated MongoDB sharded test cluster. "
            "The original standalone MongoDB database on port 27017 is untouched."
        )
        st.divider()
        st.subheader("🧪 PostgreSQL ACID Transaction Testing")

        st.caption(
            "Run a controlled transaction test to demonstrate "
            "Atomicity, Consistency, Isolation and Durability."
        )

        if st.button("▶ Run ACID Test"):
            try:
                from utils.db import run_acid_test

                acid_results = run_acid_test()

                st.markdown("#### ACID Test Results")

                for test_name, status in acid_results:
                    if status == "PASSED":
                        st.success(f"{test_name}: PASSED")
                    elif status == "FAILED":
                        st.error(f"{test_name}: FAILED")
                    else:
                        st.info(f"{test_name}: {status}")

            except Exception as e:
                st.error(f"ACID test failed: {e}")