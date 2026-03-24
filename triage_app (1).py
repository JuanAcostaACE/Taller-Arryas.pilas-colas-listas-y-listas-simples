import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Triage - Urgencias", layout="wide")

st.title("Sistema de Triage - Sala de Urgencias")

if "pacientes" not in st.session_state:
    st.session_state.pacientes = []

NIVELES = {
    1: "NIVEL 1 - Inmediato",
    2: "NIVEL 2 - Muy urgente",
    3: "NIVEL 3 - Urgente",
    4: "NIVEL 4 - Poco urgente",
    5: "NIVEL 5 - No urgente",
}

st.header("Registrar Paciente")

with st.form("registro"):
    col1, col2, col3 = st.columns(3)

    with col1:
        nombre = st.text_input("Nombre del paciente")
        edad = st.number_input("Edad", min_value=0, max_value=120, value=30)

    with col2:
        motivo = st.text_area("Motivo de consulta", height=100)
        nivel = st.selectbox(
            "Nivel de triage",
            options=[1, 2, 3, 4, 5],
            format_func=lambda x: NIVELES[x]
        )

    with col3:
        presion = st.text_input("Presion arterial (ej: 120/80)")
        fc = st.number_input("Frecuencia cardiaca (lpm)", min_value=0, max_value=300, value=80)
        temp = st.number_input("Temperatura (C)", min_value=30.0, max_value=45.0, value=36.5, step=0.1)

    submitted = st.form_submit_button("Registrar paciente", use_container_width=True)

    if submitted:
        if nombre and motivo:
            paciente = {
                "ID": len(st.session_state.pacientes) + 1,
                "Nombre": nombre,
                "Edad": edad,
                "Motivo": motivo,
                "Nivel": nivel,
                "Triage": NIVELES[nivel],
                "Presion": presion,
                "FC": fc,
                "Temp": temp,
                "Hora": datetime.now().strftime("%H:%M:%S"),
                "Estado": "En espera"
            }
            st.session_state.pacientes.append(paciente)
            st.success("Paciente " + nombre + " registrado correctamente.")
        else:
            st.error("Por favor completa el nombre y motivo de consulta.")
    
st.divider()

st.header("Pacientes en Espera")

if st.session_state.pacientes:
    df = pd.DataFrame(st.session_state.pacientes)
    df = df.sort_values("Nivel")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total pacientes", len(df))
    col2.metric("Nivel 1 (Inmediato)", len(df[df["Nivel"] == 1]))
    col3.metric("Nivel 2 (Muy urgente)", len(df[df["Nivel"] == 2]))
    col4.metric("En espera", len(df[df["Estado"] == "En espera"]))

    st.dataframe(
        df[["ID", "Nombre", "Edad", "Triage", "Motivo", "Presion", "FC", "Temp", "Hora", "Estado"]],
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Gestionar paciente")
    ids = df[df["Estado"] == "En espera"]["ID"].tolist()
    if ids:
        pid = st.selectbox("Selecciona ID del paciente", ids)
        col_a, col_b = st.columns(2)
        if col_a.button("Marcar como Atendido"):
            for p in st.session_state.pacientes:
                if p["ID"] == pid:
                    p["Estado"] = "Atendido"
            st.rerun()
        if col_b.button("Eliminar paciente"):
            st.session_state.pacientes = [p for p in st.session_state.pacientes if p["ID"] != pid]
            st.rerun()
    else:
        st.info("No hay pacientes en espera.")
else:
    st.info("No hay pacientes registrados aun.")

if st.session_state.pacientes:
    st.divider()
    st.header("Resumen por nivel de triage")
    df_stats = pd.DataFrame(st.session_state.pacientes)
    conteo = df_stats.groupby("Triage").size().reset_index(name="Cantidad")
    st.bar_chart(conteo.set_index("Triage"))
