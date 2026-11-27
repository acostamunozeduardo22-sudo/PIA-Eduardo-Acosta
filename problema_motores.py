"""
Problema Motores · Método del curso (solución del salón)
Consumo, cobro con penalización/bonificación de F.P. y banco de capacitores
para dos motores trifásicos de CA.   Ejecutar:  streamlit run problema_motores.py
Requiere: streamlit
"""
import streamlit as st

import math

HP_A_KW = 0.746
KW_A_HP = 1.341
RAIZ3 = 1.73205


def calcular_motor(potencia, unidad, volts, amps, fp, rpm, polos, hz, horas_dia=24, dias=30,
                   tarifa=3.0, fp_ref=0.95, fp_meta=0.98, iva=0.16,
                   costo_kvar=1200.0, cable_mano_obra=15000.0):
    """Cálculo exactamente como se resolvió en el salón."""
    horas = horas_dia * dias                       # 720 h
    if unidad.lower() == "hp":                     # 200 HP x 0.746 = 149.2 kW
        hp, p_sal_kw = potencia, potencia * HP_A_KW
    else:                                          # 15 kW x 1.341 = 20.11 HP
        hp, p_sal_kw = math.floor(potencia * KW_A_HP * 100 + 1e-9) / 100, potencia
    p_ent_w = RAIZ3 * volts * amps * fp            # P = √3 V I cosθ
    ns = 120 * hz / polos                          # velocidad síncrona
    desliz = (ns - rpm) / ns * 100                 # % S
    torque_lbpie = 5252 * hp / rpm                 # T = 5252 HP / RPM
    torque_nm = torque_lbpie * 1.356               # lb-pie -> N·m
    eficiencia = p_sal_kw * 1000 / p_ent_w * 100    # %η = Psal / Pent

    kwh = p_sal_kw * horas                         # energía
    cobro = kwh * tarifa                           # kWh x $3
    pen = 3 / 5 * (fp_ref / fp - 1) * 100          # % penalización
    cobro_pen = cobro * (1 + pen / 100)
    factura_1 = cobro_pen * (1 + iva)              # con IVA

    bon = 1 / 4 * (1 - fp_ref / fp_meta) * 100     # % bonificación
    cobro_bon = cobro * (1 - bon / 100)
    factura_2 = cobro_bon * (1 + iva)

    ahorro = factura_1 - factura_2

    th1 = math.degrees(math.acos(fp))              # θ1
    th2 = math.degrees(math.acos(fp_meta))         # θ2
    q1 = math.tan(math.radians(th1)) * kwh         # kVArh
    q2 = math.tan(math.radians(th2)) * kwh
    qr = q1 - q2
    c_kvar = qr / horas                            # kVAR del banco
    costo_banco = c_kvar * costo_kvar
    inversion = costo_banco + cable_mano_obra
    retorno = math.ceil(inversion / ahorro) if ahorro > 0 else None

    return dict(horas=horas, p_sal_kw=p_sal_kw, p_ent_w=p_ent_w, ns=ns,
                deslizamiento=desliz, torque_lbpie=torque_lbpie,
                torque_nm=torque_nm, eficiencia=eficiencia, kwh=kwh,
                cobro=cobro, pen=pen, cobro_pen=cobro_pen, factura_1=factura_1,
                bon=bon, cobro_bon=cobro_bon, factura_2=factura_2,
                ahorro=ahorro, theta1=th1, theta2=th2, q1=q1, q2=q2, qr=qr,
                c_kvar=c_kvar, costo_banco=costo_banco, inversion=inversion,
                retorno=retorno)


# ----------------------------------------------------------------------------
# INTERFAZ
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Problema Motores", page_icon="⚙️", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("""
<style>
    .stApp { background: #080039; color: white; }
    .block-container { max-width: 1200px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3, p { color: white !important; }
    div[data-testid="stForm"] { background: #D9D9D9; border: 5px solid #464646;
        border-radius: 12px; padding: 1.2rem 1.8rem 1.6rem 1.8rem; }
    div[data-testid="stForm"] label, div[data-testid="stForm"] p,
    div[data-testid="stForm"] span { color: #080039 !important; font-weight: 700 !important; }
    div[data-testid="stForm"] input { background: #F7F7F7 !important;
        color: #080039 !important; font-weight: 700 !important; }
    .plate-heading { color: #080039 !important; text-align: center; font-size: 1.15rem;
        font-weight: 800; letter-spacing: 2px; border-bottom: 3px solid #080039;
        padding-bottom: .5rem; margin: .2rem 0 .8rem 0; }
    div[data-testid="stFormSubmitButton"] > button { background: #D9D9D9;
        color: #080039; border: 2px solid white; border-radius: 8px;
        font-weight: 800; padding: .65rem 2.5rem; display: block; margin: 1rem auto; }
    .result-card { background: #D9D9D9; color: #080039; border-radius: 9px;
        padding: 1rem 1.2rem; margin: .4rem 0; min-height: 75px; }
    .result-name { color: #080039; font-weight: 800; font-size: .95rem; }
    .result-value { color: #080039; font-size: 1.15rem; font-weight: 600; margin-top: .25rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align:center'>⚙️ Problema Motores</h1>"
            "<p style='text-align:center; color:#D9D9D9 !important;'>Consumo, cobro y "
            "corrección de F.P. · método del curso</p>", unsafe_allow_html=True)


def placa(k, titulo, d):
    st.markdown(f"<div class='plate-heading'>{titulo}</div>", unsafe_allow_html=True)
    a, b = st.columns([2, 1])
    pot = a.number_input("POTENCIA", 0.0, 5000.0, d["pot"], 0.5, key=k + "p")
    uni = b.selectbox("UNIDAD", ["HP", "kW"], index=d["uni"], key=k + "u")
    return dict(
        potencia=pot, unidad=uni,
        volts=st.number_input("VOLTS", 0.0, 15000.0, d["v"], 1.0, key=k + "v"),
        amps=st.number_input("AMPS", 0.0, 5000.0, d["a"], 0.5, key=k + "a"),
        fp=st.number_input("FP", 0.0, 1.0, d["fp"], 0.001, format="%.3f", key=k + "f"),
        rpm=st.number_input("RPM", 0.0, 20000.0, d["rpm"], 10.0, key=k + "r"),
        polos=st.number_input("P (número de polos)", 1, 64, d["pol"], 1, key=k + "o"),
        hz=st.number_input("HZ", 0.0, 400.0, d["hz"], 1.0, key=k + "h"),
        cable_mano_obra=st.number_input("Cable + mano de obra [$]", 0.0, 1e7,
                                        d["cmo"], 1000.0, key=k + "c"))


with st.form("datos"):
    A, B = st.columns(2)
    with A:
        m1 = placa("m1", "MOTOR 1", dict(pot=15.0, uni=1, v=230.0, a=50.0, fp=0.90,
                                         rpm=2910.0, pol=2, hz=50.0, cmo=25000.0))
    with B:
        m2 = placa("m2", "MOTOR 2 (EMERSON)", dict(pot=200.0, uni=0, v=460.0, a=225.0,
                                                   fp=0.865, rpm=1785.0, pol=4, hz=60.0,
                                                   cmo=15000.0))
    st.markdown("<div class='plate-heading'>CONDICIONES</div>", unsafe_allow_html=True)
    c = st.columns(4)
    horas_dia = c[0].number_input("Horas al día", 0.0, 24.0, 24.0, 1.0)
    dias = c[1].number_input("Días", 1, 31, 30, 1)
    tarifa = c[2].number_input("Tarifa [$/kWh]", 0.0, 50.0, 3.0, 0.1)
    iva = c[3].number_input("IVA", 0.0, 0.5, 0.16, 0.01)
    c = st.columns(3)
    fp_ref = c[0].number_input("FP de referencia", 0.5, 1.0, 0.95, 0.01)
    fp_meta = c[1].number_input("FP meta", 0.5, 1.0, 0.98, 0.001, format="%.3f")
    costo_kvar = c[2].number_input("Costo [$/kVAR]", 0.0, 50000.0, 1200.0, 50.0)
    enviado = st.form_submit_button("CALCULAR")


def tarjetas(items, n=3):
    for i in range(0, len(items), n):
        for col, (nom, val) in zip(st.columns(n), items[i:i + n]):
            col.markdown(f"<div class='result-card'><div class='result-name'>{nom}"
                         f"</div><div class='result-value'>{val}</div></div>",
                         unsafe_allow_html=True)


if enviado:
    try:
        res = []
        for m in (m1, m2):
            if min(m["potencia"], m["volts"], m["amps"], m["rpm"], m["hz"]) <= 0:
                raise ValueError("Potencia, volts, amps, rpm y hz deben ser positivos.")
            if not 0 < m["fp"] <= 1:
                raise ValueError("El FP debe estar entre 0 y 1.")
            res.append(calcular_motor(**m, horas_dia=horas_dia, dias=int(dias),
                                      tarifa=tarifa, fp_ref=fp_ref, fp_meta=fp_meta,
                                      iva=iva, costo_kvar=costo_kvar))
        st.markdown("<h2 style='text-align:center'>RESULTADOS</h2>", unsafe_allow_html=True)
        for n, r in enumerate(res, 1):
            st.markdown(f"<h3>MOTOR {n}</h3>", unsafe_allow_html=True)
            tarjetas([
                ("Velocidad síncrona", f"{r['ns']:.2f} RPM"),
                ("Deslizamiento", f"{r['deslizamiento']:.2f} %"),
                ("Torque", f"{r['torque_lbpie']:.2f} lb-pie = {r['torque_nm']:.2f} N·m"),
                ("Eficiencia", f"{r['eficiencia']:.2f} %"),
                ("Potencia de salida", f"{r['p_sal_kw']:.2f} kW × {r['horas']:.0f} h"),
                ("Energía (consumo mensual)", f"{r['kwh']:,.2f} kWh"),
                ("Cobro base", f"${r['cobro']:,.2f}"),
                ("% Penalización", f"{r['pen']:.3f} %"),
                ("Factura con penalización (+IVA)", f"${r['factura_1']:,.2f}"),
                ("% Bonificación", f"{r['bon']:.3f} %"),
                ("Factura con bonificación (+IVA)", f"${r['factura_2']:,.2f}"),
                ("Ahorro mensual", f"${r['ahorro']:,.2f}"),
                ("θ₁ → θ₂", f"{r['theta1']:.2f}° → {r['theta2']:.2f}°"),
                ("Q₁ / Q₂", f"{r['q1']:,.2f} / {r['q2']:,.2f} kVArh"),
                ("Banco de capacitores", f"{r['c_kvar']:.2f} kVAR"),
                ("Costo del banco", f"${r['costo_banco']:,.2f}"),
                ("Inversión total", f"${r['inversion']:,.2f}"),
                ("Retorno de inversión", f"{r['retorno']} meses" if r["retorno"] else "No aplica"),
            ])
        a, b = res
        st.markdown("<h3>COMPARACIÓN MOTOR 2 vs MOTOR 1</h3>", unsafe_allow_html=True)
        tarjetas([
            ("Diferencia de consumo", f"{b['kwh'] - a['kwh']:,.2f} kWh"),
            ("Diferencia de factura (FP original)", f"${b['factura_1'] - a['factura_1']:,.2f}"),
            ("Diferencia de factura (FP corregido)", f"${b['factura_2'] - a['factura_2']:,.2f}"),
        ])
    except ValueError as e:
        st.error(f"No fue posible realizar el cálculo. {e}")
