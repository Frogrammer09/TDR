#FUNCIONS PER LA WEB

import os
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

def initialize():
    global df, df_norm, features, nbrs


    carpeta = os.path.dirname(os.path.abspath(__file__))
    df = pd.read_csv(os.path.join(carpeta, 'dataset.csv'))


    # Generes musicals que volem recomanar
    allowed_genres = [
        'spanish',
        'reggaeton',
        'pop',
        'latino',
        'power-pop',
        'rock'
    ]


    # Artistas que SÍ queremos recomendar
    artistas_permitidos = {
        'the weeknd',
        'billie eilish',
        'taylor swift',
        'justin bieber',
        'olivia rodrigo',
        'onerepublic',
        'calvin harris',
        'kate bush'
    }

    # Conservamos canciones donde participe al menos
    # uno de los artistas permitidos
    df = df[
        df['artists'].fillna('').str.lower().str.split(';').apply(
            lambda artistas: any(
                artista.strip() in artistas_permitidos
                for artista in artistas
            )
        )
    ].copy()




    df = df[df['track_genre'].isin(allowed_genres)].copy()

    #Eliminem aquells que tenen alguna dada nula
    df = df.dropna(subset=['track_name', 'artists', 'track_id'])

    # Filtrem cançons poc populars
    df = df[df['popularity'] >= 60].copy()


    # Eliminem duplicats
    df['track_name'] = df['track_name'].str.strip().str.lower()
    df['artists'] = df['artists'].str.strip().str.lower()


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




def new_profile():
    base = df_norm[features].sample(1).values[0].tolist()
    return {g: list(base) for g in new_genre_preferences()}




def give_song(profile, viewed, genre_preferences):
    if len(viewed) >= len(df):
        return None

    # Géneros que aún tienen canciones sin ver
    no_vistes = df.index.difference(list(viewed))
    disponibles = set(df.loc[no_vistes, 'track_genre'])

    generes = [g for g in genre_preferences if g in disponibles]
    if not generes:
        return None

    pesos = np.array([genre_preferences[g] for g in generes])
    pesos = np.clip(pesos, 0.05, 0.95)
    probabilitats = (
        0.5 * (pesos / pesos.sum())
        + 0.5 * (np.ones(len(generes)) / len(generes))
    )
    genere = np.random.choice(generes, p=probabilitats)

    # KNN usando el perfil de ESE género
    distances, indices = nbrs.kneighbors(
        np.array(profile[genere]).reshape(1, -1),
        n_neighbors=len(df)
    )
    indices = indices[0]

    mask = (~np.isin(indices, list(viewed))) & (df.loc[indices, 'track_genre'].values == genere)
    candidatas = indices[mask][:10]   # las 10 más cercanas de ese género
    return int(np.random.choice(candidatas))



def new_genre_preferences():
    return {
        'spanish': 0.5,
        'reggaeton': 0.5,
        'pop': 0.5,
        'latino': 0.5,
        'power-pop': 0.5,
        'rock': 0.5
    }





def puntua(profile, rating, song_idx, genre_preferences):
    song_vector = df_norm.loc[song_idx, features].values
    genre = df.loc[song_idx, 'track_genre']

    weight = (rating - 3) / 2
    lr = 0.4 if weight > 0 else 0.15

    user_vector = np.array(profile[genre])
    user_vector = user_vector + lr * weight * (song_vector - user_vector)
    profile[genre] = np.clip(user_vector, 0, 1).tolist()

    genre_preferences[genre] = float(
        np.clip(genre_preferences[genre] + 0.25 * weight, 0, 1)
    )
    return profile


def print_data(profile):
    # Perfil global = media de los perfiles por género
    perfil_global = np.mean(list(profile.values()), axis=0)
    distances, indices = nbrs.kneighbors(perfil_global.reshape(1, -1), n_neighbors=10)
    files = []
    for i, idx in enumerate(indices[0]):
        files.append({
            "Cançó": df.loc[idx, 'track_name'],
            "Artista": df.loc[idx, 'artists'],
            "Gènere": df.loc[idx, 'track_genre'],
            "Similitud": f"{1 - distances[0][i] / np.sqrt(len(features)):.2%}",
        })
    return pd.DataFrame(files)


def get_spotify_link(idx):
    return f"https://open.spotify.com/intl-es/track/{df.loc[idx, 'track_id']}"


def get_embed_link(idx):
    return f"https://open.spotify.com/embed/track/{df.loc[idx, 'track_id']}"

