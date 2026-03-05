import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime
import os
import urllib.parse
from streamlit_option_menu import option_menu

# --- CONFIGURATION ---
st.set_page_config(page_title="Fund Rotate Management System", page_icon="🏦", layout="wide", initial_sidebar_state="expanded")

# --- INITIALIZE DATA FILES ---
# Create CSV files if they don't exist
def init_data():
    if not os.path.exists("members.csv"):
        df_members = pd.DataFrame(columns=["Member ID", "Name", "Place", "Age", "Email", "Contact Number", "Additional Info", "Join Date", "Has Won"])
        df_members.to_csv("members.csv", index=False)
        
    if not os.path.exists("payments.csv"):
        df_payments = pd.DataFrame(columns=["Payment ID", "Member ID", "Month", "Amount", "Status", "Method", "Date"])
        df_payments.to_csv("payments.csv", index=False)
        
    if not os.path.exists("winners.csv"):
        df_winners = pd.DataFrame(columns=["Month Number", "Winner Name", "Member ID", "Date", "Fund Amount"])
        df_winners.to_csv("winners.csv", index=False)

init_data()

# --- LOAD DATA FUNCTIONS ---
def load_data(file_name):
    return pd.read_csv(file_name)

def save_data(df, file_name):
    df.to_csv(file_name, index=False)
    # Also save a backup as Excel for members and winners
    try:
        if file_name == "members.csv":
            df.to_excel("members_backup.xlsx", index=False)
        elif file_name == "winners.csv":
            df.to_excel("winners_backup.xlsx", index=False)
    except Exception as e:
        pass # Excel dependency might not be installed (openpyxl), ignore if it fails

# --- CUSTOM CSS ---
def inject_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Card layout for metrics */
        .metric-card {
            background-color: #1E1E1E;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.5), 0 2px 4px -2px rgba(0, 0, 0, 0.25);
            border: 1px solid #333333;
            margin-bottom: 20px;
            transition: all 0.3s ease;
            color: #E0E0E0;
        }
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.6), 0 4px 6px -4px rgba(0, 0, 0, 0.4);
        }
        .metric-title {
            font-size: 0.875rem;
            color: #A0A0A0;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .metric-value {
            font-size: 2rem;
            color: #FFFFFF;
            font-weight: 700;
            margin-top: 8px;
        }

        /* Animations */
        div[data-testid="stVerticalBlock"] > div {
            animation: fadeIn 0.5s ease-out;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Buttons styling */
        .stButton>button {
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.2s ease;
        }
        .stButton>button:hover {
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.5);
        }
        
        /* Hero Section */
        .hero {
            background: linear-gradient(135deg, #1E1E1E 0%, #2D2D2D 100%);
            border-radius: 16px;
            padding: 40px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.5);
            margin-bottom: 30px;
        }
        .hero h1 {
            color: #FFFFFF;
            font-size: 2.5rem;
            font-weight: 800;
            margin-bottom: 10px;
        }
        .hero p {
            color: #A0A0A0;
            font-size: 1.1rem;
        }
        
        /* Hide row index on st.table/dataframe */
        thead tr th:first-child {display:none}
        tbody th {display:none}
        
        </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# --- SESSION STATE ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'role' not in st.session_state:
    st.session_state.role = None
if 'username' not in st.session_state:
    st.session_state.username = None

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.title("💳 Fund Rotate Mgmt")
    st.markdown("---")

    if not st.session_state.logged_in:
        page = option_menu(
            "Navigation", 
            ["Home", "Login"], 
            icons=['house', 'box-arrow-in-right'], 
            menu_icon="cast", 
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#A0A0A0", "font-size": "18px"}, 
                "nav-link": {"font-size": "15px", "text-align": "left", "margin":"5px", "--hover-color": "#333333", "border-radius": "8px", "color": "#E0E0E0"},
                "nav-link-selected": {"background-color": "#3B82F6", "color": "white", "font-weight": "600"},
            }
        )
    else:
        if st.session_state.role == "Admin":
            pages = ["Home", "Admin Dashboard", "Add Members", "Members List", "Payment Tracker", "Select Winner", "Winner History", "Fund Calculator", "QR Payment Page", "Logout"]
            icons = ["house", "speedometer2", "person-plus", "people", "cash-coin", "dice-5", "trophy", "calculator", "qr-code-scan", "box-arrow-right"]
        else:
            pages = ["Home", "Winner History", "Fund Calculator", "QR Payment Page", "Logout"]
            icons = ["house", "trophy", "calculator", "qr-code-scan", "box-arrow-right"]
        
        page = option_menu(
            "Navigation", 
            pages, 
            icons=icons, 
            menu_icon="cast", 
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#A0A0A0", "font-size": "18px"}, 
                "nav-link": {"font-size": "15px", "text-align": "left", "margin":"5px", "--hover-color": "#333333", "border-radius": "8px", "color": "#E0E0E0"},
                "nav-link-selected": {"background-color": "#3B82F6", "color": "white", "font-weight": "600"},
            }
        )

# --- HELPER FUNCTIONS ---
def logout():
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None
    st.rerun()

if page == "Logout":
    logout()

# ----------------- PAGES -----------------

if page == "Home":
    st.markdown('<div class="hero"><h1>🏦 Fund Rotate Management System</h1><p>Kerala Kuri / Chit Fund Management - Secure, Automated, and Transparent.</p></div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card" style="text-align:center;">
            <h3>📊 Analytics</h3>
            <p style="color:#A0A0A0; font-size:14px;">Track fund collection and winner history in real-time.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="metric-card" style="text-align:center;">
            <h3>🛡️ Secure</h3>
            <p style="color:#A0A0A0; font-size:14px;">Role-based access for Admin and Members.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div class="metric-card" style="text-align:center;">
            <h3>🎲 Fair Selection</h3>
            <p style="color:#A0A0A0; font-size:14px;">Automated random winner generation with history.</p>
        </div>
        """, unsafe_allow_html=True)

elif page == "Login":
    st.title("Secure Login 🔒")
    st.write("Please select your role and login.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Admin Login")
        admin_user = st.text_input("Username", key="admin_user")
        admin_pass = st.text_input("Password", type="password", key="admin_pass")
        if st.button("Login as Admin"):
            if admin_user == "admin" and admin_pass == "admin123":
                st.session_state.logged_in = True
                st.session_state.role = "Admin"
                st.session_state.username = "Admin"
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error("Invalid Admin credentials. (Hint: admin / admin123)")
                
    with col2:
        st.subheader("Member Login")
        members = load_data("members.csv")
        if not members.empty:
            member_phone = st.text_input("Enter Registered Contact Number")
            if st.button("Login as Member"):
                if str(member_phone) in members["Contact Number"].astype(str).values:
                    st.session_state.logged_in = True
                    st.session_state.role = "Member"
                    member_name = members[members["Contact Number"].astype(str) == str(member_phone)]["Name"].iloc[0]
                    st.session_state.username = member_name
                    st.success(f"Welcome, {member_name}!")
                    st.rerun()
                else:
                    st.error("Contact number not found. Please contact Admin.")
        else:
            st.info("No members registered yet.")

elif page == "Admin Dashboard":
    st.title("📊 Admin Dashboard")
    
    members = load_data("members.csv")
    payments = load_data("payments.csv")
    winners = load_data("winners.csv")
    
    total_members = len(members)
    total_fund = 0
    if not payments.empty and "Amount" in payments.columns:
        total_fund = pd.to_numeric(payments[payments['Status'] == 'Paid']['Amount'], errors='coerce').sum()
        
    remaining_members = len(members[members["Has Won"] == "No"]) if not members.empty else 0
    current_winner = winners.iloc[-1]["Winner Name"] if not winners.empty else "None"
    
    col1, col2, col3, col4 = st.columns(4)
    
    col1.markdown(f'<div class="metric-card"><div class="metric-title">Total Members</div><div class="metric-value">{total_members}</div></div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="metric-card"><div class="metric-title">Total Fund Collected</div><div class="metric-value">₹ {total_fund:,.2f}</div></div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="metric-card"><div class="metric-title">Remaining Members</div><div class="metric-value">{remaining_members}</div></div>', unsafe_allow_html=True)
    col4.markdown(f'<div class="metric-card"><div class="metric-title">Last Winner</div><div class="metric-value" style="font-size:1.5rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{current_winner}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # CHARTS
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Monthly Collection Trend")
        if not payments.empty:
            paid_df = payments[payments["Status"] == "Paid"]
            if not paid_df.empty:
                trend = paid_df.groupby("Month")["Amount"].sum().reset_index()
                fig = px.bar(trend, x="Month", y="Amount", color_discrete_sequence=["#3B82F6"], template="plotly_dark")
                fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No paid collections yet.")
        else:
            st.info("No payments data available.")
            
    with c2:
        st.subheader("Winner Status Distribution")
        if not members.empty:
            status_counts = members["Has Won"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig2 = px.pie(status_counts, names="Status", values="Count", hole=0.6, color_discrete_sequence=["#10B981", "#EF4444"], template="plotly_dark")
            fig2.update_layout(margin=dict(l=0, r=0, t=30, b=0), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No members added yet.")

elif page == "Add Members":
    st.title("👤 Add New Member")
    st.markdown("Enter details to register a new member into the Fund Rotate loop.")
    
    with st.form("add_member_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *")
            place = st.text_input("Place / Location *")
            age = st.number_input("Age", min_value=18, max_value=100, step=1)
        with col2:
            contact = st.text_input("Contact Number * (e.g. 9876543210)")
            email = st.text_input("Email ID")
            additiona_info = st.text_area("Additional Information", height=68)
            
        submit = st.form_submit_button("Add Member", use_container_width=True)
        
        if submit:
            if name and place and contact:
                members = load_data("members.csv")
                member_id = f"MEM{len(members) + 1:03d}"
                new_member = pd.DataFrame([{
                    "Member ID": member_id, "Name": name, "Place": place, "Age": age, 
                    "Email": email, "Contact Number": contact, "Additional Info": additiona_info,
                    "Join Date": datetime.now().strftime("%Y-%m-%d"), "Has Won": "No"
                }])
                members = pd.concat([members, new_member], ignore_index=True)
                save_data(members, "members.csv")
                st.success(f"✅ Member {name} added successfully! (ID: {member_id})")
            else:
                st.error("Please fill in all mandatory fields (*)")

elif page == "Members List":
    st.title("👥 Members List")
    st.write("View and edit currently registered members. Data is automatically backup up.")
    
    members = load_data("members.csv")
    if not members.empty:
        # Use data editor to allow inline editing
        edited_df = st.data_editor(members, hide_index=True, use_container_width=True, num_rows="dynamic")
        
        if st.button("Save Changes"):
            save_data(edited_df, "members.csv")
            st.success("Changes saved successfully to CSV and Excel!")
            st.rerun()
            
        csv = edited_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Data as CSV",
            data=csv,
            file_name='kuri_members_export.csv',
            mime='text/csv',
        )
    else:
        st.info("No members to display. Add members from the 'Add Members' tab.")

elif page == "Payment Tracker":
    st.title("💵 Member Payment Tracker")
    
    members = load_data("members.csv")
    payments = load_data("payments.csv")
    
    if not members.empty:
        col1, col2 = st.columns(2)
        with col1:
            target_month = st.selectbox("Select Month", [f"{datetime.now().strftime('%B %Y')}", "January 2026", "February 2026", "March 2026", "April 2026"])
        with col2:
            st.write("Record new payment:")
            member_sel = st.selectbox("Select Member", members["Name"].tolist())
            amount = st.number_input("Amount (₹)", min_value=0, value=5000, step=500)
            pmt_method = st.selectbox("Payment Method", ["QR / UPI", "Manual / Cash", "Bank Transfer"])
            
            if st.button("Mark as Paid"):
                member_id = members[members["Name"] == member_sel]["Member ID"].iloc[0]
                payment_id = f"PMT{len(payments) + 1:04d}"
                new_payment = pd.DataFrame([{
                    "Payment ID": payment_id, "Member ID": member_id, "Month": target_month,
                    "Amount": amount, "Status": "Paid", "Method": pmt_method, 
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M")
                }])
                payments = pd.concat([payments, new_payment], ignore_index=True)
                save_data(payments, "payments.csv")
                st.success(f"Payment of ₹{amount} received from {member_sel} via {pmt_method}.")
                st.rerun()
                
        st.markdown("### Payment Records")
        filtered_payments = payments[payments["Month"] == target_month]
        if not filtered_payments.empty:
            # Merge with members to get names
            display_df = pd.merge(filtered_payments, members[["Member ID", "Name"]], on="Member ID", how="left")
            st.dataframe(display_df[["Payment ID", "Name", "Month", "Amount", "Method", "Date"]], use_container_width=True, hide_index=True)
        else:
            st.info(f"No payments recorded for {target_month}.")
    else:
        st.warning("Please add members first.")

elif page == "Select Winner":
    st.title("🎲 Random Winner Selection")
    
    members = load_data("members.csv")
    winners = load_data("winners.csv")
    payments = load_data("payments.csv")
    
    if not members.empty:
        eligible_members = members[members["Has Won"] == "No"]
        
        st.markdown("""
        <div class="metric-card" style="text-align:center;">
            <h3>Monthly Cycle Engine</h3>
            <p>Automatically selects proportional to members who have NOT won yet.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.write(f"**Eligible Members Remaining:** {len(eligible_members)}")
        
        if len(eligible_members) > 0:
            month_label = st.text_input("Month Label (e.g. Month 5 - March)", value=f"Month {len(winners)+1} - {datetime.now().strftime('%B')}")
            fund_amt = st.number_input("Fund Amount to Award (₹)", min_value=0, value=50000)
            
            if st.button("🎰 Select Random Winner", type="primary", use_container_width=True):
                # Animate a bit
                with st.spinner("Spinning the wheel... Selecting random winner..."):
                    import time
                    time.sleep(2)
                    
                    winner = eligible_members.sample(n=1).iloc[0]
                    winner_id = winner["Member ID"]
                    winner_name = winner["Name"]
                    contact = winner["Contact Number"]
                    
                    # Update winners
                    new_winner = pd.DataFrame([{
                        "Month Number": month_label,
                        "Winner Name": winner_name,
                        "Member ID": winner_id,
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Fund Amount": fund_amt
                    }])
                    winners = pd.concat([winners, new_winner], ignore_index=True)
                    save_data(winners, "winners.csv")
                    
                    # Update members
                    members.loc[members["Member ID"] == winner_id, "Has Won"] = "Yes"
                    save_data(members, "members.csv")
                    
                    st.success(f"🎉 Congratulations! {winner_name} is selected as the winner for {month_label}!")
                    st.balloons()
                    
                    # WhatsApp Integration
                    wa_msg = urllib.parse.quote(f"🎉 Congratulations! You have been selected as the Fund Rotate (Kuri) Winner for {month_label}! Fund amount: ₹{fund_amt}. Please contact the admin.")
                    wa_link = f"https://wa.me/91{contact}?text={wa_msg}"
                    
                    st.markdown(f"""
                        <a href="{wa_link}" target="_blank">
                            <button style="background-color:#25D366; color:white; padding:10px 20px; border:none; border-radius:8px; cursor:pointer; font-weight:bold;">
                                💬 Send WhatsApp Notification to {winner_name}
                            </button>
                        </a>
                    """, unsafe_allow_html=True)
        else:
            st.success("All members have received the fund. The cycle is complete!")
            if st.button("Reset Cycle"):
                members["Has Won"] = "No"
                save_data(members, "members.csv")
                
                # Clear winners or archive them
                winners.to_csv(f"winners_archive_{datetime.now().strftime('%Y%m%d')}.csv", index=False)
                df_winners = pd.DataFrame(columns=["Month Number", "Winner Name", "Member ID", "Date", "Fund Amount"])
                save_data(df_winners, "winners.csv")
                
                st.success("Cycle resetted! All members are eligible again.")
                st.rerun()

elif page == "Winner History":
    st.title("🏆 Winner History Tracker")
    
    winners = load_data("winners.csv")
    
    if not winners.empty:
        st.dataframe(winners, use_container_width=True, hide_index=True)
        
        csv = winners.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download History",
            data=csv,
            file_name='winner_history.csv',
            mime='text/csv',
        )
    else:
        st.info("No winners have been selected yet.")

elif page == "Fund Calculator":
    st.title("🧮 Monthly Fund Calculator")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        num_m = st.number_input("Total Number of Members", min_value=1, value=20)
        contrib = st.number_input("Monthly Contribution per Member (₹)", min_value=0, value=2500, step=100)
        admin_fee_pct = st.slider("Admin Fee / Commission (%)", min_value=0.0, max_value=20.0, value=2.0, step=0.5)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        total_monthly = num_m * contrib
        admin_fee = total_monthly * (admin_fee_pct / 100)
        winner_fund = total_monthly - admin_fee
        
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin-top:0;">Calculation Results</h3>
            <p><strong>Total Monthly Collection:</strong> <span style="font-size:1.5rem; color:#10B981; font-weight:bold;">₹ {total_monthly:,.2f}</span></p>
            <p><strong>Admin Commission ({admin_fee_pct}%):</strong> ₹ {admin_fee:,.2f}</p>
            <hr>
            <p><strong>Actual Fund to Winner:</strong> <span style="font-size:1.5rem; color:#2563EB; font-weight:bold;">₹ {winner_fund:,.2f}</span></p>
            <p style="font-size:0.8rem; color:#6B7280; margin-top:10px;">Cycle Duration: {num_m} Months</p>
        </div>
        """, unsafe_allow_html=True)

elif page == "QR Payment Page":
    st.title("📲 UPI QR Payment System")
    st.markdown("Scan the QR code below using Google Pay, PhonePe, Paytm, or any UPI app to pay your monthly contribution.")
    
    # Enter UPI ID for the Fund Admin
    upi_id = "yourname@upi"
    amount = "0" # Variable amount
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("<div class='metric-card' style='text-align:center;'>", unsafe_allow_html=True)
        st.subheader("Scan to Pay")
        
        # We construct a UPI string and use an external API to generate the QR code
        fixed_amt = st.checkbox("Pay Fixed Amount")
        if fixed_amt:
            amount_val = st.number_input("Amount", value=2500)
            upi_str = f"upi://pay?pa={upi_id}&pn=Fund+Rotate+Admin&am={amount_val}&cu=INR"
        else:
            upi_str = f"upi://pay?pa={upi_id}&pn=Fund+Rotate+Admin&cu=INR"
            
        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={urllib.parse.quote(upi_str)}"
        
        st.image(qr_url, width=250)
        st.markdown(f"**UPI ID:** `{upi_id}`")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        st.subheader("Upload Payment Receipt")
        st.write("Members can upload a screenshot of their successful payment for admin verification.")
        
        members = load_data("members.csv")
        if not members.empty:
            member = st.selectbox("Select Your Name", members["Name"].tolist())
            img = st.file_uploader("Upload Screenshot", type=["jpg", "png", "jpeg"])
            
            if st.button("Submit Receipt"):
                if img is not None:
                    st.success(f"Receipt uploaded successfully for {member}! Waiting for Admin verification.")
                else:
                    st.error("Please upload an image first.")
        else:
            st.info("No members registered.")
        st.markdown("</div>", unsafe_allow_html=True)
