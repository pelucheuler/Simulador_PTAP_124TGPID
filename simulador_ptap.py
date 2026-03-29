import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import datetime
import random

# ==========================================
# CONFIGURACIÓN DE PÁGINA
# ==========================================
st.set_page_config(page_title="SCADA PTAP - RealTime - SofIA", page_icon="💧", layout="wide")

# ==========================================
# 1. MOTOR GRÁFICO DEL SCADA ANIMADO (SVG)
# ==========================================
def render_scada_ptap(vfd_hz, nivel_tanque, presion_filtro, cloro_inv, coag_inv, turbidez, cloro_ppm, estado_planta, retrolavado, lang, power_on):
    c_on = "#39A900"
    c_off = "#95A5A6"
    c_alarm = "#E74C3C"
    c_warn = "#F1C40F"
    c_water = "#3498DB"
    c_mud = "#8D6E63"
    
    # Animaciones solo si hay energía, la planta no ha fallado y hay Hz
    anim_bomba = f"spin {max(0.1, 3.0 - (vfd_hz/20.0))}s linear infinite" if vfd_hz > 0 and estado_planta and power_on else "none"
    anim_flujo = "flow 1s linear infinite" if vfd_hz > 0 and estado_planta and power_on else "none"
    
    color_filtro = c_alarm if presion_filtro > 85 else (c_warn if presion_filtro > 60 else c_water)
    color_cloro = c_alarm if cloro_ppm < 1.0 or cloro_ppm > 2.0 else c_on
    if cloro_ppm == 0: color_cloro = c_water # Si no hay cloro, se ve azul normal
    color_agua_cruda = c_mud if turbidez > 50 else c_water
    
    altura_liq = (nivel_tanque / 100.0) * 120
    y_liq = 270 - altura_liq

    t_title = "HMI SCADA - WATER TREATMENT PLANT (WTP)" if lang == 'en' else "HMI SCADA - PLANTA DE TRATAMIENTO DE AGUA POTABLE (PTAP)"
    t_raw = "RAW WATER" if lang == 'en' else "AGUA CRUDA"
    t_vfd = "P-01 (VFD)"
    t_coag = "COAGULANT" if lang == 'en' else "COAGULANTE"
    t_filter = "FILTER DP" if lang == 'en' else "FILTRO DP"
    t_backwash_active = "BACKWASH ACTIVE" if lang == 'en' else "RETROLAVADO ACTIVO"
    t_cl = "CHLORINE" if lang == 'en' else "CLORO"
    t_tank = "MAIN TANK" if lang == 'en' else "TANQUE PRINCIPAL"
    t_flow = "FLOWMETER" if lang == 'en' else "CAUDALÍMETRO"
    t_city = "CITY NETWORK" if lang == 'en' else "RED CIUDAD"
    t_analyzer = "QUALITY ANALYZER" if lang == 'en' else "ANALIZADOR CALIDAD"
    t_turb = "Turbidity:" if lang == 'en' else "Turbidez:"
    t_cl_ppm = "Free Cl:" if lang == 'en' else "Cloro Libre:"
    t_pwr_status = "PWR: ON" if power_on else "PWR: OFF"

    svg = f"""
    <style>
        @keyframes spin {{ 100% {{ transform: rotate(360deg); }} }}
        @keyframes flow {{ 100% {{ stroke-dashoffset: -20; }} }}
        .scada-txt {{ font-family: Arial, sans-serif; font-size: 12px; font-weight: bold; fill: #333; }}
        .scada-val {{ font-family: 'Courier New', monospace; font-size: 16px; font-weight: bold; fill: #00324D; }}
        .pipe {{ stroke: {c_water}; stroke-width: 6; fill: none; stroke-dasharray: 10,5; animation: {anim_flujo}; }}
        .pipe-mud {{ stroke: {color_agua_cruda}; stroke-width: 6; fill: none; stroke-dasharray: 10,5; animation: {anim_flujo}; }}
    </style>
    <svg viewBox="0 0 900 420" width="100%" height="100%" style="background-color: #F8F9FA; border: 2px solid #BDC3C7; border-radius: 8px;">
        <rect x="0" y="5" width="900" height="40" fill="#00324D"/>
        <text x="20" y="30" font-family="Arial" font-size="16" font-weight="bold" fill="#FFF">{t_title}</text>
        
        <circle cx="850" cy="25" r="8" fill="{c_on if power_on else c_alarm}"/>
        <text x="790" y="30" font-family="Arial" font-size="12" font-weight="bold" fill="#FFF">{t_pwr_status}</text>

        <path d="M 50,220 L 150,220 L 150,170 L 250,170" class="pipe-mud"/>
        <polygon points="30,200 80,200 50,250" fill="{color_agua_cruda}"/>
        <text x="30" y="265" class="scada-txt">{t_raw}</text>
        
        <g style="transform-box: fill-box; transform-origin: center; animation: {anim_bomba};">
            <circle cx="150" cy="220" r="20" fill="{c_on if (vfd_hz > 0 and power_on) else c_off}" stroke="#333" stroke-width="2"/>
            <path d="M 140,210 L 160,220 L 140,230 Z" fill="#FFF"/>
        </g>
        <text x="120" y="255" class="scada-txt">{t_vfd}</text>
        <rect x="110" y="130" width="80" height="30" fill="#FFF" stroke="#333"/>
        <text x="120" y="150" class="scada-val">{vfd_hz if power_on else 0} Hz</text>

        <rect x="200" y="70" width="60" height="60" fill="#9B59B6" stroke="#333" rx="5"/>
        <text x="205" y="65" class="scada-txt">{t_coag}</text>
        <text x="210" y="105" class="scada-val" fill="#FFF">{coag_inv:.1f}L</text>
        <path d="M 230,130 L 230,170" stroke="#9B59B6" stroke-width="4" stroke-dasharray="5,2" fill="none" style="animation: {anim_flujo};"/>

        <rect x="250" y="120" width="120" height="150" fill="#ECF0F1" stroke="#333" stroke-width="3" rx="8"/>
        <rect x="255" y="140" width="110" height="40" fill="#BDC3C7"/>
        <rect x="255" y="180" width="110" height="40" fill="#7F8C8D"/>
        <rect x="255" y="220" width="110" height="45" fill="{color_filtro}"/>
        <text x="280" y="110" class="scada-txt">{t_filter}</text>
        <rect x="270" y="180" width="80" height="30" fill="#FFF" stroke="#333"/>
        <text x="280" y="200" class="scada-val" fill="{c_alarm if presion_filtro>85 else '#333'}">{presion_filtro:.1f}%</text>
        <text x="260" y="290" class="scada-txt" fill="{c_on if retrolavado else c_off}">{'RETROLAVADO ACTIVO' if retrolavado else ''}</text>

        <path d="M 370,240 L 500,240 L 500,120" class="pipe"/>

        <rect x="420" y="70" width="60" height="60" fill="#F1C40F" stroke="#333" rx="5"/>
        <text x="430" y="65" class="scada-txt">{t_cl}</text>
        <text x="425" y="105" class="scada-val" fill="#333">{cloro_inv:.1f}L</text>
        <path d="M 480,100 L 500,100" stroke="#F1C40F" stroke-width="4" stroke-dasharray="5,2" fill="none" style="animation: {anim_flujo};"/>

        <rect x="470" y="170" width="140" height="120" fill="#FFF" stroke="#333" stroke-width="3"/>
        <rect x="472" y="{y_liq}" width="136" height="{altura_liq}" fill="{color_cloro}" style="transition: all 0.5s ease;"/>
        <text x="480" y="160" class="scada-txt">{t_tank}</text>
        <rect x="500" y="220" width="80" height="30" fill="rgba(255,255,255,0.8)" stroke="#333"/>
        <text x="510" y="240" class="scada-val">{nivel_tanque:.1f}%</text>

        <path d="M 610,260 L 750,260" class="pipe"/>
        <circle cx="700" cy="260" r="15" fill="#E67E22" stroke="#333" stroke-width="2"/>
        <text x="680" y="295" class="scada-txt">{t_flow}</text>
        
        <polygon points="750,220 850,220 850,300 750,300" fill="#95A5A6" stroke="#333" stroke-width="2"/>
        <rect x="770" y="240" width="20" height="30" fill="#F1C40F"/>
        <rect x="810" y="240" width="20" height="30" fill="#F1C40F"/>
        <text x="765" y="210" class="scada-txt">{t_city}</text>

        <rect x="680" y="70" width="180" height="100" fill="#ECF0F1" rx="5" stroke="#00324D" stroke-width="2"/>
        <text x="690" y="90" class="scada-txt" fill="#00324D">{t_analyzer}</text>
        <text x="690" y="115" class="scada-txt" fill="#00324D">{t_turb}</text>
        <text x="770" y="115" class="scada-val" fill="{c_alarm if turbidez > 50 else '#2ECC71'}">{turbidez} NTU</text>
        <text x="690" y="140" class="scada-txt" fill="#00324D">{t_cl_ppm}</text>
        <text x="770" y="140" class="scada-val" fill="{color_cloro}">{cloro_ppm:.1f} ppm</text>
    </svg>
    """
    return svg

# ==========================================
# 2. ESTILOS Y MEMORIA DEL SISTEMA
# ==========================================
st.markdown("""
<style>
    .stApp { background-color: #FFFFFF; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    .alarm-box { background-color: #FDEDEC; border-left: 5px solid #E74C3C; padding: 15px; border-radius: 5px; margin-bottom: 15px; color: #C0392B; font-weight: bold;}
    section[data-testid="stSidebar"] { background-color: #EAECEE !important; border-right: 3px solid #3498DB; }
    section[data-testid="stSidebar"] * { color: #2C3E50 !important; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

LANG = {
    'es': {
        'login_title': '💧 SCADA PTAP - RealTime - 10 Misiones',
        'login_inst': 'Bienvenido al Cuarto de Control. Debes energizar la planta, arrancar de cero y completar el volumen meta.',
        'login_label': 'Ingresa tu Nombre / Turno:',
        'start': 'INICIAR TURNO REACTIVO',
        'op_header': '👨‍🔧 Operador',
        'op_title': '💧 SCADA PTAP - Simulador de Operación vSofIA',
        'progress_m3': 'Progreso (m³ acumulados)',
        'meta_v': 'Meta',
        'pwr_btn': '⚡ ENERGÍA PRINCIPAL',
        'vfd_ctrl': 'Velocidad Bomba P-01 (Hz)',
        'coag_ctrl': 'Bomba Coagulante (%)',
        'cl_ctrl': 'Bomba Cloro (%)',
        'backwash': '🔄 INICIAR RETROLAVADO',
        'update_btn': '🚀 Ejecutar Acción SCADA',
        'storm': '⚠️ ¡ALERTA METEOROLÓGICA! Lluvias torrenciales en la cuenca. La turbidez se disparó.',
        'game_over': '❌ PLANTA DETENIDA. Has fallado en tu turno.',
        'success': '🏆 ¡VOLUMEN META COMPLETADO! Turno exitoso.',
        'theory_btn': '🔎 Validar Teoría',
        'theory_err': '❌ Teoría incorrecta. Sumas 1 fallo teórico.',
        'theory_ok': '✅ OK Teórico.',
        'download': '📥 Descargar Reporte de Eficiencia (CSV)'
    },
    'en': {
        'login_title': '💧 SCADA WTP - RealTime - 10 Missions',
        'login_inst': 'Welcome to the Control Room. Energize the plant, start from scratch, and complete the target volume.',
        'login_label': 'Enter your Name / Shift:',
        'start': 'START REACTIVE SHIFT',
        'op_header': '👨‍🔧 Operator',
        'op_title': '💧 SCADA WTP - Operation Simulator vSofIA',
        'progress_m3': 'Progress (Accumulated m³)',
        'meta_v': 'Goal',
        'pwr_btn': '⚡ MAIN POWER',
        'vfd_ctrl': 'Pump P-01 Speed (Hz)',
        'coag_ctrl': 'Coagulant Pump (%)',
        'cl_ctrl': 'Chlorine Pump (%)',
        'backwash': '🔄 START BACKWASH',
        'update_btn': '🚀 Execute SCADA Action',
        'storm': '⚠️ WEATHER ALERT! Torrential rains in the basin. Turbidity spiked.',
        'game_over': '❌ PLANT STOPPED. You failed your shift.',
        'success': '🏆 TARGET VOLUME COMPLETED! Successful shift.',
        'theory_btn': '🔎 Validate Theory',
        'theory_err': '❌ Incorrect theory. +1 theory fault.',
        'theory_ok': '✅ Theory OK.',
        'download': '📥 Download Efficiency Report (CSV)'
    }
}

if 'registrado' not in st.session_state:
    st.session_state.registrado = False
    st.session_state.lang = 'es'

META_VOLUMEN = 640.0

# INICIALIZACIÓN DE ESTADO (Tanque al 20%, inicio limpio)
if 'estado' not in st.session_state:
    st.session_state.estado = {
        'time_simulated_h': 0.0, 'planta_activa': True, 'causa_falla': "",
        'nivel_tanque': 20.0, 'presion_filtro': 10.0,
        'inv_cloro': 500.0, 'inv_coag': 500.0,
        'turbidez': 15, 'cloro_ppm': 0.0,
        'agua_producida': 0.0, 'agua_calidad_ok': 0.0,
        'retrolavado_activo': False, 'storm_event_active': False
    }

if 'metricas' not in st.session_state:
    st.session_state.metricas = {'fallos_teoria': 0, 'errores_criticos': 0}

if 'misiones' not in st.session_state:
    st.session_state.misiones = {'v_m4': None, 'v_m5': None, 'v_m7': None, 'v_m9': None}

# ==========================================
# 3. PANTALLA DE INICIO 
# ==========================================
if not st.session_state.registrado:
    lang_temp = 'en' if st.session_state.lang == 'en' else 'es'
    t_login = LANG[lang_temp]
    
    col_l1, col_l2 = st.columns(2)
    with col_l2:
        idioma = st.radio("Idioma / Language:", ["Español", "English"])
        st.session_state.lang = 'es' if idioma == "Español" else 'en'
        
    with col_l1:
        st.title(LANG[st.session_state.lang]['login_title'])
        st.info(LANG[st.session_state.lang]['login_inst'])
        nombre = st.text_input(LANG[st.session_state.lang]['login_label'])
        
    if st.button(LANG[st.session_state.lang]['start'], type="primary"):
        if nombre:
            st.session_state.registrado = True
            st.session_state.nombre = nombre
            st.rerun()
        else:
            st.warning("⚠️ Ingresa un nombre")
    st.stop()

t = LANG[st.session_state.lang]

# ==========================================
# 4. LÓGICA DE SIMULACIÓN REACTIVA
# ==========================================
TIME_DELTA_H = 0.1 

def run_simulation_step(time_delta, hz, coag_pct, cl_pct, backwash_req, main_power):
    e = st.session_state.estado
    m = st.session_state.metricas
    
    if not e['planta_activa'] or e['agua_producida'] >= META_VOLUMEN:
        return

    # Si no hay energía, las bombas no funcionan aunque los sliders tengan valores
    if not main_power:
        hz = 0
        coag_pct = 0
        cl_pct = 0

    if e['agua_producida'] >= (META_VOLUMEN * 0.4) and e['agua_producida'] <= (META_VOLUMEN * 0.7):
        if not e['storm_event_active']:
            e['turbidez'] = 180
            e['storm_event_active'] = True
    elif e['agua_producida'] > (META_VOLUMEN * 0.7):
        e['turbidez'] = max(15, e['turbidez'] - 20 * time_delta)
        
    inflow = (hz / 60.0) * 100.0
    
    # La ciudad demanda si la planta está activa y hay algo de agua, independientemente de la energía de PTAP
    demanda = 80.0 if e['nivel_tanque'] > 2 else 0.0
    
    if backwash_req and not e['retrolavado_activo'] and main_power:
        e['nivel_tanque'] = max(0.0, e['nivel_tanque'] - 20.0)
        e['presion_filtro'] = 10.0
        
    delta_vol = (inflow - demanda) * time_delta
    e['nivel_tanque'] = min(100.0, max(0.0, e['nivel_tanque'] + (delta_vol / 500.0 * 100.0)))
    
    demanda_real = demanda * time_delta
    e['agua_producida'] += demanda_real
    e['time_simulated_h'] += time_delta
    
    factor_mud_prevention = 1.0 if (coag_pct > (e['turbidez'] / 6.0)) else 4.0
    inflow_real = inflow * time_delta
    e['presion_filtro'] = min(100.0, max(0.0, e['presion_filtro'] + (inflow_real * factor_mud_prevention * 0.15)))
    
    consumo_cl = (cl_pct / 100.0) * 10.0 * time_delta
    consumo_coag = (coag_pct / 100.0) * 10.0 * time_delta
    
    e['inv_cloro'] = max(0.0, e['inv_cloro'] - consumo_cl)
    e['inv_coag'] = max(0.0, e['inv_coag'] - consumo_coag)
    
    if inflow > 0:
        e['cloro_ppm'] = ( (cl_pct / 100.0) * 10.0 * 10.0) / inflow
    else:
        # Si no entra agua, el cloro residual en tubería cae a cero
        e['cloro_ppm'] = 0.0
        
    if e['agua_producida'] > 0 and (1.0 <= e['cloro_ppm'] <= 2.0):
        e['agua_calidad_ok'] += demanda_real
        
    # Validaciones de Fallo Crítico
    if e['nivel_tanque'] >= 99.0:
        e['planta_activa'] = False
        e['causa_falla'] = "Tanque principal rebosado por exceso de flujo." if st.session_state.lang == 'es' else "Main tank overflow."
        m['errores_criticos'] += 1
    elif e['agua_producida'] > 10.0 and e['nivel_tanque'] <= 1.0:
        e['planta_activa'] = False
        e['causa_falla'] = "Tanque principal vacío. Bombas de red cavitaron." if st.session_state.lang == 'es' else "Main tank empty. Red pumps cavitated."
        m['errores_criticos'] += 1
        
    if e['presion_filtro'] >= 90.0:
        e['planta_activa'] = False
        e['causa_falla'] = "Colapso mecánico del filtro por sobrepresión." if st.session_state.lang == 'es' else "Filter collapsed due to overpressure."
        m['errores_criticos'] += 1
        
    if e['agua_producida'] > 20.0 and (e['inv_cloro'] <= 1.0 or e['inv_coag'] <= 1.0):
        e['planta_activa'] = False
        e['causa_falla'] = "Desabastecimiento químico. Parada por bioseguridad." if st.session_state.lang == 'es' else "Chemical shortage. Biosecurity stoppage."
        m['errores_criticos'] += 1

# ==========================================
# 5. PANEL LATERAL (CONTROLES HMI)
# ==========================================
st.sidebar.markdown(f"### {t['op_header']}: {st.session_state.nombre}")
st.sidebar.metric(t['progress_m3'], f"{st.session_state.estado['agua_producida']:.1f} m³", f"{t['meta_v']}: {META_VOLUMEN:.0f}")
st.sidebar.markdown("---")

# Nuevo: Switch de Energía
main_power = st.sidebar.toggle(t['pwr_btn'], value=False)
st.sidebar.markdown("---")

# Sliders inician en 0 para obligar al arranque manual
st.sidebar.markdown(f"### 🎛️ {t['vfd_ctrl']}")
vfd_hz = st.sidebar.slider("", 0, 60, 0, 1, key="slider_hz")

st.sidebar.markdown(f"### 🧪 {t['coag_ctrl']}")
dose_coag = st.sidebar.slider("", 0, 100, 0, 5, key="slider_coag")
st.sidebar.markdown(f"### 🧪 {t['cl_ctrl']}")
dose_cl = st.sidebar.slider("", 0, 100, 0, 5, key="slider_cl")

st.sidebar.markdown("### 🔧 MANTENIMIENTO")
backwash_req = st.sidebar.button(t['backwash'], key="btn_backwash")
st.sidebar.button(t['update_btn'], type="primary", use_container_width=True)

run_simulation_step(TIME_DELTA_H, vfd_hz, dose_coag, dose_cl, backwash_req, main_power)

# ==========================================
# 6. RENDERIZADO DEL DASHBOARD MAIN
# ==========================================
st.markdown(f"<h2 style='text-align: center; color: #00324D;'>{t['op_title']}</h2>", unsafe_allow_html=True)

if st.session_state.estado['turbidez'] > 100:
    st.error(t['storm'])
if not st.session_state.estado['planta_activa']:
    st.markdown(f"<div class='alarm-box'>{t['game_over']}<br>Motivo: {st.session_state.estado['causa_falla']}</div>", unsafe_allow_html=True)
elif st.session_state.estado['agua_producida'] >= META_VOLUMEN:
    st.success(t['success'])
    st.balloons()

scada_html = render_scada_ptap(
    vfd_hz, 
    st.session_state.estado['nivel_tanque'], 
    st.session_state.estado['presion_filtro'], 
    st.session_state.estado['inv_cloro'], 
    st.session_state.estado['inv_coag'],
    st.session_state.estado['turbidez'],
    st.session_state.estado['cloro_ppm'],
    st.session_state.estado['planta_activa'],
    backwash_req,
    st.session_state.lang,
    main_power
)
components.html(scada_html, height=450)

# ==========================================
# 7. 10 MISIONES GAMIFICADAS 
# ==========================================
st.markdown("---")
miss_title = "📋 CURRENT MISSIONS" if st.session_state.lang == 'en' else "📋 MISIONES DEL TURNO"
st.markdown(f"### {miss_title}")

col_m1, col_m2 = st.columns(2)
e_m = st.session_state.estado

with col_m1:
    st.markdown("#### 🚀 Operational (Reactive)" if st.session_state.lang == 'en' else "#### 🚀 Operacional (Reactivo)")
    m1_t = "1. Maintain Tank Level between 40% and 60%." if st.session_state.lang == 'en' else "1. Mantener Nivel de Tanque entre 40% y 60%."
    if 40 <= e_m['nivel_tanque'] <= 60: st.write(f"✅ {m1_t}")
    else: st.write(f"⬜ {m1_t}")
    
    m2_t = "2. Achieve Optimal Chlorine between 1.0 and 2.0 ppm." if st.session_state.lang == 'en' else "2. Lograr Cloro Óptimo entre 1.0 y 2.0 ppm."
    if e_m['agua_producida'] > 5 and (1.0 <= e_m['cloro_ppm'] <= 2.0): st.write(f"✅ {m2_t}")
    else: st.write(f"⬜ {m2_t}")
    
    m3_t = "3. Perform Backwash before Filter DP reaches 60%." if st.session_state.lang == 'en' else "3. Realizar Retrolavado antes de que el Filtro DP llegue a 60%."
    if e_m['agua_producida'] > 10 and (e_m['presion_filtro'] < 60): st.write(f"✅ {m3_t}")
    else: st.write(f"⬜ {m3_t}")
    
    m6_t = "6. Handle Storm: Stabilize Filt DP with Turbidity > 100 NTU." if st.session_state.lang == 'en' else "6. Gestionar Tormenta: Estabilizar DP con Turbidez > 100 NTU."
    if e_m['turbidez'] > 100 and dose_coag >= 30 and e_m['presion_filtro'] < 80: st.write(f"✅ {m6_t}")
    elif e_m['turbidez'] > 100: st.write(f"⚠️ {m6_t} (Subir Coagulante)")
    else: st.write(f"⬜ {m6_t}")
    
    m8_t = "8. Energy Efficiency: P-01 Speed below 55 Hz when demands allow." if st.session_state.lang == 'en' else "8. Eficiencia Energética: Bomba P-01 < 55 Hz si el nivel lo permite."
    if 0 < vfd_hz < 55 and main_power and vfd_hz > 0: st.write(f"✅ {m8_t}")
    else: st.write(f"⬜ {m8_t}")
    
    m10_t = f"10. Turn Goal: Produce {META_VOLUMEN:.0f} m³ accumulated." if st.session_state.lang == 'en' else f"10. Meta del Turno: Producir {META_VOLUMEN:.0f} m³ acumulados."
    if e_m['agua_producida'] >= META_VOLUMEN: st.write(f"✅ {m10_t}")
    else: st.write(f"⬜ {m10_t} (Escapa del Cuarto de Control)")

with col_m2:
    st.markdown("#### 🔎 Theory (Validation)" if st.session_state.lang == 'en' else "#### 🔎 Teoría (Validación)")
    fallos_init = st.session_state.metricas['fallos_teoria']

    if st.session_state.lang == 'en':
        q4_opts = ["a) Increases input flow.", "b) Decreases demand.", "c) Increases pH."]
        q5_opts = ["a) 0.1 - 0.5 ppm", "b) 1.0 - 2.0 ppm", "c) 5.0 - 10.0 ppm"]
        q7_opts = ["a) 1 hour", "b) 10 hours", "c) 2 hours"]
        q9_opts = ["a) Turbidity trapped in filter beds.", "b) Chlorine too high.", "c) Filter too clean."]
    else:
        q4_opts = ["a) Aumenta caudal de entrada.", "b) Disminuye demanda.", "c) Aumenta pH."]
        q5_opts = ["a) 0.1 - 0.5 ppm", "b) 1.0 - 2.0 ppm", "c) 5.0 - 10.0 ppm"]
        q7_opts = ["a) 1 hora", "b) 10 horas", "c) 2 hours"]
        q9_opts = ["a) Turbidez atrapada en lechos filtrantes.", "b) Cloro muy alto.", "c) Filtro demasiado limpio."]

    q4_es = "¿Cómo afecta subir los Hz del VFD de la bomba P-01?"
    q4_en = "How does increasing the Hz of the P-01 VFD affect the process?"
    st.markdown(f"**4. {q4_en if st.session_state.lang == 'en' else q4_es}**")
    m4_resp = st.radio("", q4_opts, key="m4_radio", horizontal=True)
    if st.session_state.misiones['v_m4'] is None:
        if st.button(t['theory_btn'], key="btn_m4"):
            if m4_resp.startswith("a"):
                st.session_state.misiones['v_m4'] = True
                st.success(t['theory_ok'])
            else:
                st.session_state.metricas['fallos_teoria'] += 1
                st.error(t['theory_err'])
    else: st.write("✅ Verified OK." if st.session_state.lang == 'en' else "✅ Validado OK.")

    q5_es = "¿Cuál es el rango ideal de Cloro PPM para bioseguridad?"
    q5_en = "What is the ideal Chlorine PPM range for biosecurity?"
    st.markdown(f"**5. {q5_en if st.session_state.lang == 'en' else q5_es}**")
    m5_resp = st.radio("", q5_opts, key="m5_radio", horizontal=True)
    if st.session_state.misiones['v_m5'] is None:
        if st.button(t['theory_btn'], key="btn_m5"):
            if m5_resp.startswith("b"):
                st.session_state.misiones['v_m5'] = True
                st.success(t['theory_ok'])
            else:
                st.session_state.metricas['fallos_teoria'] += 1
                st.error(t['theory_err'])
    else: st.write("✅ Verified OK." if st.session_state.lang == 'en' else "✅ Validado OK.")

    q7_es = "Si tu dosificador gasta 10 L/h, y quedan 100L en el tanque (CL-01), ¿cuántas horas de operación te quedan?"
    q7_en = "If Chlorine doser spends 10 L/h, and 100L remain in the tank (CL-01), how many operation hours remain?"
    st.markdown(f"**7. {q7_en if st.session_state.lang == 'en' else q7_es}**")
    m7_resp = st.radio("", q7_opts, key="m7_radio", horizontal=True)
    if st.session_state.misiones['v_m7'] is None:
        if st.button(t['theory_btn'], key="btn_m7"):
            if m7_resp.startswith("b"):
                st.session_state.misiones['v_m7'] = True
                st.success(t['theory_ok'])
            else:
                st.session_state.metricas['fallos_teoria'] += 1
                st.error(t['theory_err'])
    else: st.write("✅ Verified OK." if st.session_state.lang == 'en' else "✅ Validado OK.")

    q9_es = "¿Por qué aumenta la Presión Diferencial (DP) en el filtro?"
    q9_en = "Why does the Differential Pressure (DP) increase in the filter?"
    st.markdown(f"**9. {q9_en if st.session_state.lang == 'en' else q9_es}**")
    m9_resp = st.radio("", q9_opts, key="m9_radio", horizontal=True)
    if st.session_state.misiones['v_m9'] is None:
        if st.button(t['theory_btn'], key="btn_m9"):
            if m9_resp.startswith("a"):
                st.session_state.misiones['v_m9'] = True
                st.success(t['theory_ok'])
            else:
                st.session_state.metricas['fallos_teoria'] += 1
                st.error(t['theory_err'])
    else: st.write("✅ Verified OK." if st.session_state.lang == 'en' else "✅ Validado OK.")

if st.session_state.metricas['fallos_teoria'] > fallos_init:
    st.rerun()

# ==========================================
# 8. FIN DE TURNO Y EXPORTACIÓN OEE
# ==========================================
if not st.session_state.estado['planta_activa'] or st.session_state.estado['agua_producida'] >= META_VOLUMEN:
    st.markdown("---")
    
    avail = (st.session_state.estado['agua_producida'] / META_VOLUMEN) * 100.0 if not st.session_state.estado['planta_activa'] else 100.0
    if st.session_state.estado['agua_producida'] >= META_VOLUMEN: avail = 100.0
    
    time_sim = max(0.01, st.session_state.estado['time_simulated_h'])
    caudal_promedio = st.session_state.estado['agua_producida'] / time_sim
    perf = (caudal_promedio / 80.0) * 100.0 if caudal_promedio <= 80 else 100.0
    
    prod_tot = max(1.0, st.session_state.estado['agua_producida'])
    qual = (st.session_state.estado['agua_calidad_ok'] / prod_tot) * 100.0
    
    penalty_theo = st.session_state.metricas['fallos_teoria'] * 2.0
    oee = max(0.0, ((avail * perf * qual) / 10000.0) - penalty_theo)

    t_kpi = "Final Shift Indicators (KPIs)" if st.session_state.lang == 'en' else "Indicadores Finales del Turno (KPIs)"
    t_avail = "Availability" if st.session_state.lang == 'en' else "Disponibilidad"
    t_perf = "Performance" if st.session_state.lang == 'en' else "Rendimiento"
    t_qual = "Quality (Chlorine)" if st.session_state.lang == 'en' else "Calidad (Cloro)"
    t_tfaults = "Theoretical Faults:" if st.session_state.lang == 'en' else "Fallos Teóricos:"
    t_cfaults = "Critical Safety Errors:" if st.session_state.lang == 'en' else "Errores Críticos Seguridad:"
    t_avgflow = "Average Flow:" if st.session_state.lang == 'en' else "Caudal Promedio:"
    t_simtime = "Simulated Shift Time:" if st.session_state.lang == 'en' else "Tiempo Turno Simulado:"

    st.markdown(f"### 📊 {t_kpi}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("OEE Global (with Penalty)", f"{oee:.1f}%")
    c2.metric(t_avail, f"{avail:.1f}%")
    c3.metric(t_perf, f"{perf:.1f}%")
    c4.metric(t_qual, f"{qual:.1f}%")
    
    st.markdown(f"**{t_tfaults}** {st.session_state.metricas['fallos_teoria']} | **{t_cfaults}** {st.session_state.metricas['errores_criticos']}")
    st.write(f"{t_avgflow} {caudal_promedio:.1f} m³/h | {t_simtime} {time_sim:.1f} h")

    df_reporte = pd.DataFrame([{
        "Fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Operador": st.session_state.nombre,
        "Idioma_Interfaz": st.session_state.lang,
        "Falla_Critica": not st.session_state.estado['planta_activa'],
        "Motivo_Falla": st.session_state.estado['causa_falla'],
        "Agua_Producida_m3": round(st.session_state.estado['agua_producida'], 1),
        "Caudal_Promedio_m3h": round(caudal_promedio, 1),
        "OEE_Global_Porcentaje": round(oee, 2),
        "Penalty_Theoretical_Faults": penalty_theo,
        "Fallos_Teoricos_Contador": st.session_state.metricas['fallos_teoria'],
        "Errores_Criticos_Seguridad": st.session_state.metricas['errores_criticos']
    }])
    
    csv = df_reporte.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=t['download'],
        data=csv,
        file_name=f"Reporte_PTAP_vSofIA_{st.session_state.nombre.replace(' ', '_')}.csv",
        mime='text/csv',
        type="primary"
    )