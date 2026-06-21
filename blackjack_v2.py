import streamlit as st
import random

# --- CONFIGURACIÓN DE LA PÁGINA WEB ---
st.set_page_config(page_title="Blackjack IA Simulator", page_icon="🎲", layout="centered")
st.title("🎲 Blackjack Simulator & Strategy")

# --- FUNCIÓN DE PUNTOS ---
def calcular_puntos(cartas):
    puntos = sum(cartas)
    while puntos > 21 and 11 in cartas:
        cartas.remove(11)
        cartas.append(1)
        puntos = sum(cartas)
    return puntos

# --- 💰 MANEJO DEL ESTADO (Para que no se borre el saldo al hacer clic) ---
if 'saldo' not in st.session_state:
    st.session_state.saldo = 1000
if 'juego_iniciado' not in st.session_state:
    st.session_state.juego_iniciado = False

# Mostrar el saldo en una tarjeta elegante
st.metric(label="Tu Banca Total", value=f"${st.session_state.saldo}")

# --- FASE DE APUESTA ---
apuesta = st.number_input("¿Cuánto deseas apostar?", min_value=10, max_value=st.session_state.saldo if st.session_state.saldo > 10 else 100, value=10, step=10)

# Botón para iniciar una nueva mano
if st.button("Repartir Cartas 🃏") or st.session_state.juego_iniciado:
    
    # Si es una nueva mano, inicializamos las cartas en el "estado de la sesión"
    if not st.session_state.juego_iniciado:
        baraja = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11] * 4
        random.shuffle(baraja)
        
        st.session_state.baraja = baraja
        st.session_state.mis_cartas = [st.session_state.baraja.pop(), st.session_state.baraja.pop()]
        st.session_state.cartas_crupier = [st.session_state.baraja.pop(), st.session_state.baraja.pop()]
        st.session_state.juego_iniciado = True
        st.session_state.resultado_mostrado = False

    mis_puntos = calcular_puntos(st.session_state.mis_cartas)
    puntos_crupier_visible = st.session_state.cartas_crupier[0]

    # Mostrar las manos en columnas bonitas
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tu Mano")
        st.write(f"Cartas: {st.session_state.mis_cartas}")
        st.info(f"**Total Puntos: {mis_puntos}**")
        
    with col2:
        st.subheader("Crupier")
        st.write(f"Visible: [{puntos_crupier_visible}, ??]")

    # Validar estados automáticos
    if mis_puntos > 21:
        st.error(f"💥 ¡Te pasaste de 21! Perdiste ${apuesta}.")
        if not st.session_state.resultado_mostrado:
            st.session_state.saldo -= apuesta
            st.session_state.resultado_mostrado = True
        st.session_state.juego_iniciado = False
    elif mis_puntos == 21:
        st.success("😎 ¡Blackjack perfecto!")
        
    # Acciones del jugador (Botones interactivos en la web)
    if st.session_state.juego_iniciado:
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("Pedir Carta (Hit) ➕"):
                st.session_state.mis_cartas.append(st.session_state.baraja.pop())
                st.rerun()
                
        with col_btn2:
            if st.button("Plantarse (Stand) ✋"):
                # Juega el crupier
                puntos_crupier = calcular_puntos(st.session_state.cartas_crupier)
                while puntos_crupier < 17:
                    st.session_state.cartas_crupier.append(st.session_state.baraja.pop())
                    puntos_crupier = calcular_puntos(st.session_state.cartas_crupier)
                
                st.write(f"**Mano final del crupier:** {st.session_state.cartas_crupier} (Total: {puntos_crupier})")
                
                # Resoluciones de dinero
                if puntos_crupier > 21 or mis_puntos > puntos_crupier:
                    st.success(f"🎉 ¡Ganaste la mano! +${apuesta} 💰")
                    st.session_state.saldo += apuesta
                elif mis_puntos < puntos_crupier:
                    st.error(f"❌ El crupier gana. Perdiste ${apuesta}.")
                    st.session_state.saldo -= apuesta
                else:
                    st.warning("🤝 Empate (Push).")
                    
                st.session_state.juego_iniciado = False
                st.session_state.resultado_mostrado = True
                st.button("Ok, ir a la siguiente ronda")