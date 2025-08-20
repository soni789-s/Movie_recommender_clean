import streamlit as st
import pickle
import pandas as pd
import requests

def fetch_poster(movie_id, movie_title=None):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=2dd9cdcf3c39424905a3bd3e35f2d85d&language=en-US"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w185" + poster_path
        else:
            raise ValueError("No poster_path found in movie_id call")

    except:
        if movie_title:
            try:
                search_url = f"https://api.themoviedb.org/3/search/movie?api_key=2dd9cdcf3c39424905a3bd3e35f2d85d&query={movie_title}"
                search_resp = requests.get(search_url, timeout=10)
                search_resp.raise_for_status()
                search_data = search_resp.json()
                if search_data["results"]:
                    poster_path = search_data["results"][0].get("poster_path")
                    if poster_path:
                        return "https://image.tmdb.org/t/p/w185" + poster_path
            except:
                pass

        # Final fallback if all fails
        return "https://image.tmdb.org/t/p/w185_and_h278_face/2Ff1n3w6zP2XnuMghRkqZVQzjLI.jpg"  # TMDb fallback logo

# === Recommendation function ===
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(enumerate(distances), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        title = movies.iloc[i[0]].title
        recommended_movies.append(title)
        recommended_posters.append(fetch_poster(movie_id, title))

    return recommended_movies, recommended_posters

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

st.set_page_config(page_title="Movie Recommender", layout="wide")
st.title("🎬 Movie Recommender System")

selected_movie = st.selectbox(
    "Choose a movie to get similar recommendations:",
    movies['title'].values
)

if st.button("Recommend"):
    with st.spinner("🔍 Fetching recommendations..."):
        names, posters = recommend(selected_movie)

    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            st.image(posters[i])
            st.caption(names[i])
