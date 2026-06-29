import streamlit as st
import json
import os
import datetime

ARCHIVO_METAS = "mis_metas.json"

def cargar_metas():
    if not os.path.exists(ARCHIVO_METAS):
        return []
    with open(ARCHIVO_METAS, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_metas(metas):
    with open(ARCHIVO_METAS, "w", encoding="utf-8") as f:
        json.dump(metas, f, indent=4)

st.set_page_config(page_title="Tablero de Metas", page_icon="🎯", layout="centered")

st.title("🎯 Mi Tablero de Metas")
st.write("Un espacio sencillo para visualizar y alcanzar lo que te propones.")

metas = cargar_metas()

# --- SECCIÓN 1: AGREGAR NUEVA META ---
st.header("➕ Agregar nueva meta")
with st.form("formulario_nueva_meta", clear_on_submit=True):
    col1, col2 = st.columns([2, 1])
    with col1:
        nueva_meta = st.text_input("¿Qué quieres lograr?")
    with col2:
        # Genera un calendario interactivo
        fecha_limite = st.date_input("Fecha límite")
    
    submit = st.form_submit_button("Guardar Meta")
    
    if submit and nueva_meta:
        metas.append({
            "texto": nueva_meta, 
            "fecha": fecha_limite.strftime("%d/%m/%Y"), # Guardamos la fecha en formato día/mes/año
            "progreso": 0,
            "bitacora": [] # Iniciamos una lista vacía para las notas
        })
        guardar_metas(metas)
        st.success("¡Meta agregada con éxito!")
        st.rerun()

st.divider()

# --- SECCIÓN 2: METAS EN PROGRESO ---
st.header("⏳ En Progreso")
pendientes = [m for m in metas if m.get("progreso", 0) < 100]

if not pendientes:
    st.info("¡No tienes metas en progreso! Agrega una arriba para empezar.")
else:
    for i, meta in enumerate(metas):
        if meta.get("progreso", 0) < 100:
            st.subheader(f"📌 {meta['texto']}")
            st.caption(f"📅 Fecha límite: {meta.get('fecha', 'Sin fecha')}")
            
            # Barra deslizante
            nuevo_progreso = st.slider(
                "Arrastra para actualizar tu avance:", 
                min_value=0, 
                max_value=100, 
                value=meta.get("progreso", 0), 
                step=5, 
                key=f"slider_{i}"
            )
            st.progress(nuevo_progreso)
            
            if nuevo_progreso != meta.get("progreso", 0):
                metas[i]["progreso"] = nuevo_progreso
                guardar_metas(metas)
                if nuevo_progreso == 100:
                    st.balloons() 
                st.rerun()
            
            # --- NUEVO: BITÁCORA OCULTA EN UN EXPANDER ---
            with st.expander("📝 Bitácora de avances (Clic para abrir)"):
                # Mostrar notas anteriores si existen
                notas = meta.get("bitacora", [])
                if notas:
                    for nota in notas:
                        st.markdown(f"- {nota}")
                else:
                    st.write("Aún no hay notas. ¡Escribe tu primer avance!")
                
                # Para agregar una nueva nota sin usar form para evitar recargas complejas
                nueva_nota = st.text_input("Escribe un avance o tarea realizada:", key=f"nota_input_{i}")
                if st.button("Guardar en bitácora", key=f"btn_nota_{i}"):
                    if nueva_nota:
                        if "bitacora" not in metas[i]:
                            metas[i]["bitacora"] = []
                        # Agregamos la fecha de hoy a la nota para mayor control
                        hoy = datetime.datetime.now().strftime("%d/%m/%Y")
                        metas[i]["bitacora"].append(f"**[{hoy}]** {nueva_nota}")
                        guardar_metas(metas)
                        st.rerun()
            
            st.write("---")

st.divider()

# --- SECCIÓN 3: METAS LOGRADAS ---
st.header("✅ Logradas")
completadas = [m for m in metas if m.get("progreso", 0) == 100]

if completadas:
    for i, meta in enumerate(completadas):
        st.success(f"¡Lograste: **{meta['texto']}**! (Fecha límite original: {meta.get('fecha', 'N/A')})")
        # Mostrar la bitácora final de cómo se logró
        if meta.get("bitacora"):
            with st.expander("Ver historia de cómo se logró"):
                for nota in meta["bitacora"]:
                    st.markdown(f"- {nota}")
    
    if st.button("Limpiar historial de logros"):
        metas = [m for m in metas if m.get("progreso", 0) < 100]
        guardar_metas(metas)
        st.rerun()
else:
    st.write("Tus logros aparecerán aquí cuando la barra llegue al 100%.")
