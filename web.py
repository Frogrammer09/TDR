
import streamlit as st
from functions import (initialize, new_profile, give_song, puntua,
                       print_data, get_spotify_link, get_embed_link,
                       new_genre_preferences)

import base64
import os
import streamlit.components.v1 as components


# Configuración de la página
st.set_page_config(
    page_title="Descobreix cançons al teu gust",
    layout="centered"
)

import streamlit.components.v1 as components

#Funció que s'executa unicament el primer cop que es visita la web,
#No cada cop que l'usuari interactua
import functions

if not hasattr(functions, "df_norm"):
    initialize()


# Carpeta donde está guardado este archivo app.py
CARPETA_APP = os.path.dirname(os.path.abspath(__file__))
numSongs = 0
nom_usuari = ""


# Imagen de fondo
ruta_fons = os.path.join(CARPETA_APP, "fondo.png")


# ==================================================
# FUNCIÓN PARA PONER LA IMAGEN DE FONDO
# ==================================================

def posar_fons(ruta_imatge):
    """
    Carga una imagen como fondo de la aplicación.
    Si no encuentra la imagen, muestra un aviso
    en lugar de detener el programa.
    """

    if not os.path.isfile(ruta_imatge):
        st.warning(
            f"No s'ha trobat la imatge de fons: {ruta_imatge}"
        )
        return

    try:
        with open(ruta_imatge, "rb") as imatge:
            contingut = imatge.read()

        # Detectar el formato real de la imagen
        if contingut.startswith(b"\x89PNG\r\n\x1a\n"):
            format_imatge = "png"
        elif contingut.startswith(b"\xff\xd8\xff"):
            format_imatge = "jpeg"
        else:
            format_imatge = "jpeg"

        imatge_base64 = base64.b64encode(
            contingut
        ).decode("utf-8")

        css = f"""
        <style>
        .stApp {{
            background-image: url(
                "data:image/{format_imatge};base64,{imatge_base64}"
            );
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """

        st.markdown(css, unsafe_allow_html=True)

    except OSError as error:
        st.warning(
            f"No s'ha pogut carregar la imatge de fons: {error}"
        )


# Posar totes les lletres en blanc
st.markdown("""
<style>

/* Textos en blanc, amb una mica d'ombra perquè es llegeixin sobre el fons */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h5,
.stApp p,
.stApp label,
.stApp li,
.stApp a {
    color: #FFFFFF !important;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.8);
}

/* Botons amb fons ple */
.stButton button,
.stLinkButton a {
    background-color: #1DB954 !important;   /* verd Spotify */
    color: #000000 !important;
    border: none !important;
    border-radius: 24px !important;
    font-weight: 600 !important;
    text-shadow: none !important;
}

.stButton button p,
.stLinkButton a p {
    color: #000000 !important;
    text-shadow: none !important;
}

.stButton button:hover,
.stLinkButton a:hover {
    background-color: #1ED760 !important;
    color: #000000 !important;
}

/* Botó desactivat (Finalitzar abans de 20 cançons) */
.stButton button:disabled {
    background-color: #535353 !important;
    opacity: 0.8 !important;
}
.stButton button:disabled p {
    color: #B3B3B3 !important;
}

/* Barra de puntuar: targeta amb el color de l'embed de Spotify */
.stSlider {
    background-color: #282828;
    padding: 1rem 1.5rem 1.5rem 1.5rem;
    border-radius: 12px;
}

/* Camp de text */
.stTextInput input {
    color: #FFFFFF !important;
    background-color: rgba(0, 0, 0, 0.45) !important;
}

</style>
""", unsafe_allow_html=True)


# Aplicar el fondo
posar_fons(ruta_fons)


# Inicializar el estado de la aplicación
if "pantalla" not in st.session_state:
    st.session_state.pantalla = "inici"


st.title("Recomanador de cançons amb Machine Learning​")



# PANTALLA 1: INICIO
if st.session_state.pantalla == "inici":

    # Centrar el botó
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.write("")
        st.write("")

        st.markdown("<h3 style='text-align:center;'>Descobreix el teu gust musical en minuts i valora la teva experiència</h3>", unsafe_allow_html=True)

        st.write("")

        with st.expander("Com funciona?"):
            st.write(" 1. El programa et mostrarà cançons aleatòries.")
            st.write(" 2. Puntua les cançons de l'1 al 5.")
            st.write(" 3. Descobreix noves cançons al teu gust!")
            st.write(" 4. Fes un formulari de 2min per enregistrar els teus resultats.")
            st.write("")

        with st.expander("¿Cómo funciona? (ESP)"):
                    st.write(" 1. El programa te mostrará canciones aleatorias.")
                    st.write(" 2. Puntúa las canciones del 1 al 5.")
                    st.write(" 3. ¡Descubre nuevas canciones a tu gusto!")
                    st.write(" 4. Haz un formulario de 2min para registrar tus resultados.")
                    st.write("")
            
        # Espai per centrar el botó
        st.markdown(
            "<h5 style='text-align:center;'>Durada aprox. 10 min</h5>",
            unsafe_allow_html=True
        )

        if st.button("Començar", use_container_width=True):
            st.session_state.pantalla = "crear o accedir a l'usuari"
            st.rerun()


# PANTALLA 2: REGISTRAR-SE
elif st.session_state.pantalla == "crear o accedir a l'usuari":

    st.write("")
    st.write("")

    nom_usuari = st.text_input("Introdueix el teu nom: (Aquesta dada no es guarda)")

    if st.button("Començar"):
        if nom_usuari.strip() == "":
            st.error("Ha ha, molt graciós. Ara que tothom s'ha rigut, introdueix un nom d'usuari.", icon="🤨")
        else:
            #Agafa el nom d'usuari i crea un perfil
            st.session_state.nombre = nom_usuari.strip()
            st.session_state.perfil = new_profile()
            st.session_state.genre_preferences = new_genre_preferences()

            #Creem un nou diccionari de cançons vistes = 0
            st.session_state.vistes = set()
            st.session_state.num_songs = 0

            st.session_state.canco_actual = give_song(
                st.session_state.perfil,
                st.session_state.vistes,
                st.session_state.genre_preferences
            )

            # Marquem la cançó com a vista immediatament
            if st.session_state.canco_actual is not None:
                st.session_state.vistes.add(
                    st.session_state.canco_actual
                )

            st.session_state.pantalla = "Puntua"
            st.rerun()


# PANTALLA 3: PUNTUAR
elif st.session_state.pantalla == "Puntua":
    idx = st.session_state.canco_actual

    st.write(f"Benvingut/da, {st.session_state.nombre} 👋")
    st.caption(f"Cançons valorades: {st.session_state.num_songs}")

    #Crea un iframe amb la can
    components.iframe(get_embed_link(idx), height=152)

    with st.expander("No es reprodueix?"):
        st.write("Assegura't de prémer el botó del triangle.")
        st.write("Si encara no s'escolta, aquest és l'enllaç de la cançó mostrada (Spotify):", get_spotify_link(idx))
        st.write("Si el problema persisteix, si us plau, refresca pàgina.")

    rating = st.slider("Puntua la cançó:", 1, 5, 3, key=f"rating_{idx}")

    st.write("(Puntua segons les vibres, tot i que no coneixis la cançó!)")

    if st.button("Següent cançó"):
        st.session_state.perfil = puntua(
            st.session_state.perfil,
            rating,
            idx,
            st.session_state.genre_preferences
        )

        st.session_state.num_songs += 1

        # Busquem una cançó que encara no s'hagi mostrat
        st.session_state.canco_actual = give_song(
            st.session_state.perfil,
            st.session_state.vistes,
            st.session_state.genre_preferences
        )

        # La marquem com a vista immediatament
        if st.session_state.canco_actual is not None:
            st.session_state.vistes.add(
                st.session_state.canco_actual
            )
        else:
            st.session_state.pantalla = "finalitzar"

        st.rerun()

    if st.button("Finalitzar"):
        if st.session_state.num_songs < 20:
            st.info("Has de puntuar mínim 20 cançons!", icon="🎵")
        else:
            st.session_state.pantalla = "finalitzar"
            st.rerun()

    # if st.button("Finalitzar", disabled=(st.session_state.num_songs < 20)):
    #    st.session_state.pantalla = "finalitzar"
    #    st.rerun()


# PANTALLA 4: IMPRIMIR LES DADES I FORMULARI

elif st.session_state.pantalla =="finalitzar":
    st.title("Gràcies per la teva col·laboració!")

    st.write("Hem analitzat les teves dades, aquí tens una llista amb 10 cançons que et podrien agradar!")

    with st.expander("Veure recomanacions"):
        st.dataframe(print_data(st.session_state.perfil, st.session_state.vistes), use_container_width=True)

    st.markdown("<h3 style='text-align:center;'>Important!!!</h3>", unsafe_allow_html=True)
    st.write("No oblidis fer el formulari perquè s'enregistrin els resultats!! Només seràn 2min.")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
            st.link_button("​El nostre formulari​", "https://forms.gle/h35tvjKxsFXRteHz9")

