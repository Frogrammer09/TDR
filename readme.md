# Recomanador de Cançons — Treball de Recerca (TdR)

Aquest repositori conté el codi font i la base de dades del sistema de recomanació musical desenvolupat com a part pràctica del nsotre Treball de Recerca.

## Prova l'aplicació en directe
Pots interactuar amb el recomanador directament des del navegador sense instal·lar res:
    **[Obrir l'aplicació a Streamlit](https://recomanador-de-cancons.streamlit.app/)**

## Com funciona?
El programa representa cada cançó de la base de dades (`dataset.csv`) com un punt en un espai multidimensional segons les seves característiques musicals. A partir d'una cançó seleccionada per l'usuari, l'algoritme calcula la distància matemàtica respecte a la resta de temes i retorna els més propers.

## Estructura del projecte
* **`web.py`**: Interfície d'usuari creada amb el *framework* Streamlit.
* **`functions.py`**: Funcions encarregades del processament de dades i el càlcul de similituds.
* **`dataset.csv`**: Conjunt de dades amb el catàleg de cançons i els seus paràmetres.
* **`requirements.txt`**: Dependències de Python necessàries per reproduir l'entorn.
* **`fondo.png`**: Imatge de fons de l'aplicació.

## Instal·lació local
Si vols executar aquest projecte al teu ordinador:
1. Clona el repositori: `git clone https://github.com`
2. Instal·la les llibreries: `pip install -r requirements.txt`
3. Executa l'aplicació: `streamlit run web.py`
