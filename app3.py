import streamlit as st
import pandas as pd

@st.cache_data
def load_data():
    return pd.read_excel("stima_p_id_pfd.xlsx")

def get_ore_da_tabella(df, tipo, tool, emissioni, origine):
    filtro = (
        (df["TIPO DI DOCUMENTO"] == tipo) &
        (df["TOOL UTILIZZATO"] == tool) &
        (df["NUMERO DI EMISSIONI"] == emissioni) &
        (df["COMPLESSITA'"] == origine)
    )
    risultati = df[filtro]
    if not risultati.empty:
        return int(risultati["ORE TOTALI"].values[0])
    else:
        return 0

# Fattori per tipo P&ID
fattore_complessita = {
    "Processo": 1.0,
    "Distributivo": 0.8,
    "Legenda": 0.8,
    "Interconnetting": 0.8,
    "Tipico": 0.8,
    "Macchine": 0.8
}

# Inizio interfaccia
st.set_page_config(page_title="Stima PFD e P&ID", layout="centered")
st.title("🧮 Stima Ore per PFD e P&ID")

df = load_data()

# ✅ Pulisce spazi da tutte le intestazioni
df.columns = df.columns.str.strip()

# 🐛 Debug: mostra le colonne effettive
st.write("📋 Colonne trovate nel file Excel:")
st.write(df.columns.tolist())

# ✅ Controllo chiavi necessarie
required_cols = ["TIPO DI DOCUMENTO", "TOOL UTILIZZATO", "NUMERO DI EMISSIONI", "COMPLESSITA'", "ORE TOTALI"]
for col in required_cols:
    if col not in df.columns:
        st.error(f"❌ Colonna mancante nel file Excel: '{col}'")
        st.stop()

n_tipologie = st.number_input("🔢 Quante tipologie di documenti vuoi stimare?", min_value=1, max_value=10, value=1)

ore_totali = 0
dettaglio_stime = []

for i in range(n_tipologie):
    st.markdown("---")
    with st.expander(f"📄 Tipologia {i+1}", expanded=True):
        tipo = st.selectbox("Tipo documento", ["PFD", "P&ID"], key=f"tipo_{i}")
        tool = st.selectbox("Tool di disegno", df["TOOL UTILIZZATO"].unique(), key=f"tool_{i}")
        emissioni = st.selectbox("Numero di emissioni", sorted(df["NUMERO DI EMISSIONI"].unique()), key=f"emissioni_{i}")
        origine = st.selectbox("Origine/Complessità", df["COMPLESSITA'"].unique(), key=f"origine_{i}")
        num_doc = st.number_input("Numero di documenti", min_value=1, key=f"numdoc_{i}")
        durata_mesi = st.number_input("Durata del progetto (in mesi)", min_value=1, key=f"durata_{i}")

        tipo_pid = st.selectbox("Tipo di P&ID (solo se documento è P&ID)", list(fattore_complessita.keys()), key=f"tipo_pid_{i}") if tipo == "P&ID" else "Processo"

        ore_disegno = get_ore_da_tabella(df, tipo, tool, emissioni, origine)
        fattore = fattore_complessita.get(tipo_pid, 1.0) if tipo == "P&ID" else 1.0
        ore = ore_disegno * num_doc * fattore

        # Aggiunta ore gestione solo per P&ID con "SOLO DRAFTING"
        if tipo == "P&ID" and "SOLO DRAFTING" in origine.upper():
            persone = (num_doc / 150)
            ore_fisse = persone * 160 * durata_mesi
            ore += ore_fisse
            st.info(f"➕ Ore gestione progetto aggiunte: {int(ore_fisse)}")

        st.success(f"Ore stimate per questa tipologia: {int(ore)}")
        dettaglio_stime.append((f"Tipologia {i+1}", int(ore)))
        ore_totali += ore

# Riepilogo finale
st.markdown("---")
st.subheader("📊 Riepilogo totale")
for nome, ore in dettaglio_stime:
    st.write(f"{nome}: **{ore} ore**")
st.write(f"### 🧾 Totale complessivo: {int(ore_totali)} ore")
