import requests

API_KEY = "VNK0LzfyyOWxEjvKNbhb"  # ← remplace par ta vraie clé API Roboflow
PROJECT = "parking-spot-occupancy-detection-fvphs"
VERSION = "1"
IMAGE_PATH = "parking.jpg"  # ← image à analyser

URL = f"https://detect.roboflow.com/{PROJECT}/{VERSION}?api_key={API_KEY}"

with open(IMAGE_PATH, "rb") as image_file:
    response = requests.post(URL, files={"file": image_file}, verify=False)

# Vérification de la réponse
if response.status_code == 200:
    predictions = response.json()
    print("✅ Résultats :")
    print(predictions)
else:
    print("❌ Erreur lors de la requête :")
    print("Code HTTP :", response.status_code)
    print("Message :", response.text)
