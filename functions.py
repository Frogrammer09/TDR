#FUNCIONS PER LA WEB

import os
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

def initialize():
    global df, df_norm, features, nbrs

    carpeta = os.path.dirname(os.path.abspath(__file__))
    df = pd.read_csv(os.path.join(carpeta, 'dataset.csv'))

        # Artistes que apareixen en gèneres indis (els traurem després)
    generes_indis = ['indian', 'pop-film']
    artistes_indis = set(
        a.strip().lower()
        for llista in df.loc[df['track_genre'].isin(generes_indis), 'artists'].dropna()
        for a in llista.split(';')
    )

    # Artistes indis que vols treure a mà (els de la teva taula)
    artistes_indis |= {
        'bilal saeed', 'darshan raval', 'arijit singh', 'tanishk bagchi',
        'imran khan', 'arjun kanungo', 'king', 'maninder buttar', 'gur sidhu', 'kamal khan', 
        'khan bhaini', 'karan randhawa', 'nira ishq', 'gurinder gill', 'gminxr', 'shinda kahlon',
        'chani nattan', 'shasings', 'dhibu ninan thomas', 'kapil kapilan', 'tanzeel khan',
        'aashna hegde', 'siddhu kumar', 'vineeth sreenivasan', 'sivaangi krishnakumar',
        'dhibu ninan thomas', 'navaan sandhu', 'tegi pannu', 'manni sandhu', 'yg', 'karan aujla',
        'sidhu moose wala'

    }

    # Generes musicals que volem recomanar
    allowed_genres = [
        'spanish',
        'reggaeton',
        'pop',
        'latino',
        'rock'
    ]

    df = df[df['track_genre'].isin(allowed_genres)].copy()

    #Eliminem aquells que tenen alguna dada nula
    df = df.dropna(subset=['track_name', 'artists', 'track_id'])

    # Filtrem cançons poc populars
    df = df[df['popularity'] >= 65].copy()

    # Eliminem duplicats
    df['track_name'] = df['track_name'].astype(str).str.strip().str.lower()
    df['artists'] = df['artists'].astype(str).str.strip().str.lower()
    df = df[~df['track_name'].isin(['none', 'nan', 'null', ''])].copy()

    df = df[~df['artists'].apply(
        lambda x: any(a.strip() in artistes_indis for a in x.split(';'))
    )].copy()

    df = df.drop_duplicates(
        subset=['track_name', 'artists']
    ).reset_index(drop=True)

    # Característiques musicals
    features = [
        'danceability',
        'energy',
        'speechiness',
        'acousticness',
        'instrumentalness',
        'liveness',
        'valence',
        'tempo',
        'loudness'
    ]

    # Normalitzem les dades
    df_norm = df.copy()

    for col in features:
        min_val = df[col].min()
        max_val = df[col].max()

        if max_val != min_val:
            df_norm[col] = (df[col] - min_val) / (max_val - min_val)
        else:
            df_norm[col] = 0.0

    # Creem el model KNN
    nbrs = NearestNeighbors(
        n_neighbors=min(10, len(df)),
        algorithm='auto',
        metric='euclidean'
    ).fit(df_norm[features].values)

    print(df['track_genre'].value_counts())
    print(df.columns.tolist())
    print(df['track_genre'].value_counts().head(30))
    print(df[['track_name', 'artists']].head(10))


def new_profile():
    return df_norm[features].sample(1).values[0].tolist()


def give_song(profile, viewed, genre_preferences):
    if len(viewed) >= len(df):
        return None

    distances, indices = nbrs.kneighbors(
        np.array(profile).reshape(1, -1),
        n_neighbors=len(df)
    )
    distances, indices = distances[0], indices[0]

    # Traiem les cançons ja vistes
    mask = ~np.isin(indices, list(viewed))
    indices, distances = indices[mask], distances[mask]
    if len(indices) == 0:
        return None

    generes_cand = df.loc[indices, 'track_genre'].values

    # Triem el gènere amb probabilitat proporcional a la preferència
    generes = [g for g in genre_preferences if g in set(generes_cand)]
    pesos = np.array([genre_preferences[g] for g in generes])
    pesos = np.clip(pesos, 0.01, 0.95)
    probabilitats = (
        0.8 * (pesos / pesos.sum())
        + 0.2 * (np.ones(len(generes)) / len(generes))
    )
    genere = np.random.choice(generes, p=probabilitats)

    # Dins del gènere, una de les 10 més properes
    sel = np.where(generes_cand == genere)[0][:20]
    return int(indices[np.random.choice(sel)])


def new_genre_preferences():
    return {
        'spanish': 0.5,
        'reggaeton': 0.5,
        'pop': 0.5,
        'latino': 0.5,
        'rock': 0.5
    }


def puntua(profile, rating, song_idx, genre_preferences):

    song_vector = df_norm.loc[song_idx, features].values
    user_vector = np.array(profile)

    # Actualitzem el perfil musical
    weight = (rating - 3) / 2
    lr = 0.2 if weight > 0 else 0.25

    user_vector = user_vector + lr * weight * (
        song_vector - user_vector
    )

    # Actualitzem la preferència pel gènere
    genre = df.loc[song_idx, 'track_genre']
    step = 0.12 if weight > 0 else 0.2

    genre_preferences[genre] = float(
        np.clip(genre_preferences[genre] + step * weight, 0, 1)
    )

    return np.clip(user_vector, 0, 1).tolist()


def print_data(profile, viewed=()):
    # Les 10 cançons més properes que no s'han valorat
    distances, indices = nbrs.kneighbors(
        np.array(profile).reshape(1, -1), n_neighbors=len(df)
    )
    indices, distances = indices[0], distances[0]
    mask = ~np.isin(indices, list(viewed))
    indices, distances = indices[mask][:10], distances[mask][:10]

    files = []
    for i, idx in enumerate(indices):
        files.append({
            "Cançó": df.loc[idx, 'track_name'],
            "Artista": df.loc[idx, 'artists'],
            "Gènere": df.loc[idx, 'track_genre'],
            "Similitud": f"{1 - distances[i] / np.sqrt(len(features)):.2%}",
        })
    return pd.DataFrame(files)

def get_spotify_link(idx):
    return f"https://open.spotify.com/intl-es/track/{df.loc[idx, 'track_id']}"


def get_embed_link(idx):
    return f"https://open.spotify.com/embed/track/{df.loc[idx, 'track_id']}"
 