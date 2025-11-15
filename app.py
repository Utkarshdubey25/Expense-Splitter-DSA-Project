import streamlit as st
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

st.set_page_config(page_title="FairSplit", layout="wide")

# Set a stylish background and white fonts for the app
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1557682224-5b8590cd9ec5");
        background-size: cover;
        background-attachment: fixed;
        background-repeat: no-repeat;
        color: white;
    }
    input, textarea {
        color: white !important;
        background-color: rgba(0, 0, 0, 0.5) !important;
    }
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        color: white !important;
        background-color: rgba(0, 0, 0, 0.5) !important;
    }
    .stButton > button {
        color: white !important;
        background-color: rgba(0, 0, 0, 0.7);
        border: 1px solid white;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Helper Functions ---
def draw_graph(transfers, people):
    """Draws a directed graph of who pays whom."""
    G = nx.DiGraph()
    for payer, payee, amount in transfers:
        if amount > 0:
            G.add_edge(people[payer], people[payee], weight=amount)
    pos = nx.spring_layout(G)
    fig, ax = plt.subplots()
    nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=500, font_size=10, ax=ax)
    nx.draw_networkx_edge_labels(G, pos, edge_labels={(u, v): f"₹{d['weight']:.2f}" for u, v, d in G.edges(data=True)}, ax=ax)
    st.pyplot(fig)

def calculate_settlements(amounts):
    """Returns a list of (payer, payee, amount) to settle debts optimally."""
    n = len(amounts)
    total = sum(amounts)
    per_head = total / n if n > 0 else 0
    # Calculate net balance for each person
    net = [amt - per_head for amt in amounts]
    # List of (index, net_balance)
    creditors = [(i, x) for i, x in enumerate(net) if x > 0]
    debtors = [(i, -x) for i, x in enumerate(net) if x < 0]
    i, j = 0, 0
    transfers = []
    while i < len(debtors) and j < len(creditors):
        debtor_idx, debt = debtors[i]
        creditor_idx, credit = creditors[j]
        pay = min(debt, credit)
        transfers.append((debtor_idx, creditor_idx, pay))
        debtors[i] = (debtor_idx, debt - pay)
        creditors[j] = (creditor_idx, credit - pay)
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    return transfers

# --- Sidebar Input ---
st.sidebar.title("Expense Splitter")
n = st.sidebar.number_input("Enter number of people", min_value=0, step=1)

# --- Main Input Form ---
people = []
amounts = []
if n > 0:
    st.header("Enter Details")
    for i in range(int(n)):
        cols = st.columns(2)
        with cols[0]:
            name = st.text_input(f"Name of person {i+1}", key=f"name_{i}")
        with cols[1]:
            amount = st.number_input(f"Amount paid by {name or f'person {i+1}'}", step=1.0, format="%.2f", key=f"amt_{i}")
        people.append(name or f"Person {i+1}")
        amounts.append(amount)

# --- Settlement Logic and Output ---
if n > 1 and st.button("Settle Now"):
    st.subheader("Settlement Summary")
    total = sum(amounts)
    per_head = total / n if n > 0 else 0
    st.write(f"**Total Spendings:** ₹{total:.2f}")
    st.write(f"**Per Head Expenditure:** ₹{per_head:.2f}")

    transfers = calculate_settlements(amounts)

    # Show settlement table
    st.write("### Who pays whom?")
    if transfers:
        df = pd.DataFrame([
            {"Who Pays": people[payer], "To Whom": people[payee], "Amount": f"₹{amount:.2f}"}
            for payer, payee, amount in transfers if amount > 0
        ])
        st.table(df)
    else:
        st.write("No settlements needed. Everyone has paid their share.")

    # Show graph
    st.write("### Settlement Graph")
    draw_graph(transfers, people)
