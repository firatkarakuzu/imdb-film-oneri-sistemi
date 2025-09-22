import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- Tema & Genel Ayarlar ---
st.set_page_config(page_title="🎬 IMDB Film Öneri Sistemi", layout="wide")

# CSS ile modern stil
st.markdown("""
    <style>
        /* Sayfanın genel arka planını beyaz yap */
        .main {
            background-color: #ffffff !important;
        }
        body {
            background-color: #ffffff !important;
        }

        /* Film kartları */
        .film-card {
            background: #000000;
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 14px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.08);
            transition: all 0.2s ease-in-out;
        }
        .film-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 15px rgba(0,0,0,0.18);
        }
        .film-title {
            font-size: 20px;
            font-weight: 600;
            color: #000000;
            margin-bottom: 6px;
        }
        .film-info {
            font-size: 15px;
            color: #2c3e50;
        }
        .film-info b {
            color: #16a085;
        }
    </style>
""", unsafe_allow_html=True)


# --- Başlık ---
st.markdown("<h1 style='text-align:center;'>🎬 IMDB Film Öneri Sistemi</h1>", unsafe_allow_html=True)
st.write("📌 Sevdiğin bir filmi seç, sana benzer filmleri keşfet. Aşağıdaki sekmelerden veri analizlerini de inceleyebilirsin.")

# --- Veri Yükleme ---
@st.cache_data
def load_data():
    ratings = pd.read_csv("c:/users/firat/Desktop/imdb/users.data",
                          sep="\\t",
                          names=["user_id","item_id","rating","timestamp"])
    movies = pd.read_csv("c:/users/firat/Desktop/imdb/movie_id_titles.csv")
    data = pd.merge(ratings, movies, on="item_id")
    return data

data = load_data()

# Kullanıcı-Film Matrisi
pivot_table = data.pivot_table(index="user_id", columns="title", values="rating")

# --- Sekmeler ---
tab1, tab2 = st.tabs(["🎯 Film Önerileri", "📊 Veri Analizi"])

# --- Sekme 1: Film Önerileri ---
with tab1:
    st.subheader("🎥 Film Seç ve Öneriler Al")
    col1, col2 = st.columns([2,1])
    with col1:
        all_movies = list(pivot_table.columns)
        selected_movie = st.selectbox("Bir film seç:", sorted(all_movies))
    with col2:
        min_votes = st.slider("Minimum oy sayısı filtresi", 50, 300, 100, step=10)

    if selected_movie:
        movie_ratings = pivot_table[selected_movie]
        similar_movies = pivot_table.corrwith(movie_ratings)
        similar_movies = pd.DataFrame(similar_movies, columns=["Benzerlik"])
        similar_movies.dropna(inplace=True)

        # Oy sayısı ekle
        movie_stats = data.groupby("title")["rating"].count()
        similar_movies = similar_movies.join(movie_stats.rename("Oy Sayısı"))

        # Filtrele ve sırala
        recommendations = (
            similar_movies[similar_movies["Oy Sayısı"] >= min_votes]
            .sort_values("Benzerlik", ascending=False)
            .head(10)
        )

        st.markdown(f"### 🎯 **'{selected_movie}' filmine benzer filmler**")
        for film, row in recommendations.iterrows():
            st.markdown(f"""
                <div class="film-card">
                    <h4>🎞 {film}</h4>
                    <p>🔗 Benzerlik: <b>{row['Benzerlik']:.2f}</b><br>
                    🗳️ Oy Sayısı: <b>{row['Oy Sayısı']}</b></p>
                </div>
            """, unsafe_allow_html=True)

# --- Sekme 2: Veri Analizi ---
# --- Sekme 2: Veri Analizi ---
with tab2:
    st.subheader("🏆 En Çok Oy Alan 10 Film")
    top_films = data.groupby("title")["rating"].count().sort_values(ascending=False).head(10)

    col1, col2 = st.columns(2)

    with col1:
        fig, ax = plt.subplots(figsize=(3, 2))
        sns.barplot(x=top_films.values, y=top_films.index, ax=ax, palette="crest")
        ax.set_xlabel("Oy Sayısı")
        ax.set_ylabel("Film")
        plt.tight_layout()
        st.pyplot(fig)

    with col2:
        st.subheader("📈 Puan Dağılımları")
        fig, ax = plt.subplots(figsize=(3, 2))
        sns.histplot(data["rating"], bins=10, kde=False, color="#16a085", ax=ax)
        ax.set_xlabel("Puan")
        ax.set_ylabel("Frekans")
        plt.tight_layout()
        st.pyplot(fig)

    st.subheader("🔥 Popüler Filmler Arası Korelasyon Matrisi")
    populer_filmler = top_films.index
    corr_matrix = pivot_table[populer_filmler].corr()

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="YlOrRd", ax=ax, cbar=True)
    plt.tight_layout()
    st.pyplot(fig)
