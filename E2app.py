import streamlit as st
from PIL import Image, ImageDraw
import tempfile
import requests
from io import BytesIO

# Paramètres du modèle
API_KEY = "VNK0LzfyyOWxEjvKNbhb"
MODEL_ID = "parking-spot-occupancy-detection-fvphs"
MODEL_VERSION = "1"
URL = f"https://detect.roboflow.com/{MODEL_ID}/{MODEL_VERSION}?api_key={API_KEY}"

st.title("Détection de places de parking")

# Upload image
img_data = st.file_uploader("Image du parking", type=["jpg", "jpeg", "png"])

if img_data:
    image = Image.open(img_data).convert("RGB")
    st.image(image, caption="Image originale", use_container_width=True)

    # Sauvegarde temporaire
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        image.save(tmp.name)
        path = tmp.name

    # Appel API Roboflow avec certificat ignoré
    with open(path, "rb") as image_file:
         with st.spinner("⏳ Analyse de l’image en cours…"):
            try:
                response = requests.post(URL, files={"file": image_file}, verify=False)
                response.raise_for_status()
                result = response.json()
            except Exception as e:
                st.error(f"Erreur lors de l'appel à l'API : {e}")
                st.stop()

    # Dessin des bounding boxes
    draw = ImageDraw.Draw(image)
    classes = []
    for p in result["predictions"]:
        x = p["x"]
        y = p["y"]
        w = p["width"]
        h = p["height"]
        label = p["class"]
        confidence = round(p["confidence"] * 100)

        # Coordonnées rectangle
        x0 = x - w / 2
        y0 = y - h / 2
        x1 = x + w / 2
        y1 = y + h / 2

        # Couleurs selon la classe
        color = "yellow" if label == "free" else "purple"
        draw.rectangle([x0, y0, x1, y1], outline=color, width=2)
        draw.text((x0, y0 - 10), f"{label} ({confidence}%)", fill=color)

        classes.append(label)

    # Affichage image annotée
    st.image(image, caption="Image avec prédictions", use_container_width=True)

    # Statistiques
    libres = classes.count("free")
    occupees = classes.count("car")
    total = libres + occupees
    taux = round((occupees / total) * 100, 1) if total else 0

    st.markdown(f"🟨 **{libres} libres** — 🟪 **{occupees} occupées**")
    st.info(f"Taux d’occupation : **{taux} %**")

    # Bouton de téléchargement
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    st.download_button(
        label="📥 Télécharger l’image annotée",
        data=buffered.getvalue(),
        file_name="prediction_parking.png",
        mime="image/png"
    )
