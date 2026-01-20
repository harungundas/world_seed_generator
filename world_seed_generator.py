import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import random

from PIL.ImageChops import offset
from noise import snoise2

# Sayfa Yapılandırması
st.set_page_config(page_title="World Seed Generator", layout="wide")
st.title("World Seed: Prosedürel Harita Oluşturucu")

# Yan Menü
with st.sidebar:
    st.header("Dünya Parametreleri")
    seed_text = st.text_input("Dünya Tohumu(Seed)", "Eldoria")
    grid_boyutu = st.slider("Harita Detayı(Grid)", 20,100,50)
    olcek = st.slider("Dünya Ölçeği(Zoom)", 10.0,100.0, 50.0)
    deniz_seviyesi= st.slider("Deniz Seviyesi", 0.1, 0.8, 0.4)

# Harita Oluşturma

# 1. Yükseklik Matrisi Tanımlama (heightmap)
# Her hücre(x,y) için bir yükseklik değeri H belirlenir
def generate_world(size, scale, seed):
    # Tohumu bir sayıya çeviriyoruz
    offset = sum(ord(char) for char in seed)

    world = np.zeros((size,size))
    for i in range(size):
        for j in range(size):
            world[i,j] = snoise2(i / scale,
                                 j / scale,
                                 octaves=6,
                                 persistence=0.5,
                                 lacunarity=2.0,
                                 base=offset)
            world[i,j] = (world[i,j] + 1) / 2
    return world

# Haritayı Üret
world_map = generate_world(grid_boyutu,olcek,seed_text)

# 2. Renklendirme ve Biyom Atama
def apply_biomes(val, water_level):
    if val < water_level:
        return [0.0,0.4,0.8]
    if val < water_level + 0.05:
        return [0.9,0.8,0.6]
    if val < 0.7:
        return [0.2,0.6,0.2]
    if val < 0.85:
        return [0.4,0.3,0.2]
    else:
        return [0.1,0.1,0.1]

colored_map = np.zeros((grid_boyutu,grid_boyutu,3))
for i in range(grid_boyutu):
    for j in range(grid_boyutu):
        colored_map[i,j] = apply_biomes(world_map[i,j], deniz_seviyesi)

# Çıktı Ekranı
col1 , col2 = st.columns([2,1])

with col1:
    st.subheader(f"{seed_text} Dünyası")
    fig, ax= plt.subplots()
    ax.imshow(colored_map)
    ax.axis('off') # Koordinat çizgilerini gizle
    st.pyplot(fig)

with col2:
    st.subheader("Ekosistem Analizi")
    total_cells = grid_boyutu * grid_boyutu
    water_cells = np.sum(world_map < deniz_seviyesi)
    land_cells = total_cells - water_cells

    st.metric("Kara Oranı: ", f"%{round((land_cells / total_cells)*100,1)}")
    st.metric("Deniz Oranı: ", f"%{round((water_cells / total_cells)*100,1)}")

    st.divider()
    st.write("**Biyom Dağılımı**")
    st.info(f"Bu dünya '{seed_text}' anahtarı kullanılarak matematiksel olarak türetilmiştir.")



