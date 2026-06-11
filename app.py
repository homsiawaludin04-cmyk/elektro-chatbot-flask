import os
import re
import pickle
import json
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, Embedding, Bidirectional, LSTM, Dropout, Dense
from flask import Flask, request, jsonify
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

# -------------------------------------------------------------------------
# IMPORT MODUL LOGIKA 
# -------------------------------------------------------------------------
from helpers.logika_info_kurikulum_matkul import get_info_kurikulum_matkul_response, load_info_kurikulum_matkul
from helpers.logika_layanan_administrasi import get_layanan_administrasi_response, load_layanan_administrasi
from helpers.logika_info_prodi_alumni import get_info_prodi_alumni_response, load_info_prodi_alumni
from helpers.logika_fasilitas_elektro import get_fasilitas_elektro_response, load_fasilitas_elektro
from helpers.logika_info_beasiswa import get_info_beasiswa_response, load_info_beasiswa
from helpers.logika_info_dosen import get_info_dosen_response, load_info_dosen
from helpers.logika_info_konsentrasi import get_info_konsentrasi_response, load_info_konsentrasi
from helpers.logika_info_kp_magang import get_info_kp_magang_response, load_info_kp_magang
from helpers.logika_info_penerimaan_mahasiswa import get_info_penerimaan_mahasiswa_response, load_info_penerimaan_mahasiswa
from helpers.logika_info_praktikum import get_info_praktikum_response, load_info_praktikum
from helpers.logika_jurnal_publikasi import get_jurnal_publikasi_response, load_jurnal_publikasi
from helpers.logika_lab_elektro import get_lab_elektro_response, load_lab_elektro
from helpers.logika_organisasi_mahasiswa import get_organisasi_mahasiswa_response, load_organisasi_mahasiswa
from helpers.logika_tugas_akhir import get_tugas_akhir_response, load_tugas_akhir

app = Flask(__name__)

# =========================================================================
# 1. INISIALISASI ASSET NLP & PIPELINE TEXT CLEANING
# =========================================================================
factory = StemmerFactory()
stemmer = factory.create_stemmer()

slang_dict = {}
try:
    with open("slang.txt", "r") as f:
        for line in f:
            if ":" in line:
                key, value = line.strip().split(":")
                slang_dict[key] = value
    print("✅ Kamus Slang dimuat.")
except FileNotFoundError:
    print("⚠️ File slang.txt tidak ditemukan, slang normalization dilewati.")

factory = StemmerFactory()
stemmer = factory.create_stemmer()
print("✅ Sastrawi Stemmer siap.")

stop_words = set()
try:
    with open("stopwords.txt", "r", encoding="utf-8") as f:
        for line in f:
            stop_words.add(line.strip())
    print("✅ Stopwords dimuat.")
except FileNotFoundError:
    print("⚠️ File stopwords.txt tidak ditemukan, stopword removal dilewati.")



def clean_text_complete(text):
    # Lowercase
    text = text.lower()

    # Regex Cleaning
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)

    # Slang Normalization
    words = text.split()
    normalized_words = []
    for word in words:
        if word in slang_dict:
            word = slang_dict[word]
        normalized_words.append(word)

    text_normalized = " ".join(normalized_words)

    # Stemming (Sastrawi)
    if text_normalized:
        text_stemmed = stemmer.stem(text_normalized)
    else:
        text_stemmed = ""

    # Stopword Removal
    final_words = []
    for word in text_stemmed.split():
        if word not in stop_words:
            final_words.append(word)

    return " ".join(final_words)

# =========================================================================
# 2. LOAD DEEP LEARNING MODEL ASSETS
# =========================================================================
try:
    model = load_model('chatbot_model_terbaik.h5', compile=False)
    print("✅ BERHASIL! Model LSTM Lokal (.h5) berhasil dimuat sempurna!")
except Exception as e:
    print(f"⚠️ Gagal me-load file model .h5 lokal: {e}")

try:
    with open('tokenizer_py.pkl', 'rb') as handle:
        tokenizer = pickle.load(handle)
        
    with open('label_encoder_py.pkl', 'rb') as handle:
        label_encoder = pickle.load(handle)

    classes_blank = label_encoder.classes_.tolist()
    
    print("✅ BERHASIL! Tokenizer Lokal dan Label Encoder Lokal sukses dipasang.")
except Exception as e:
    print(f"⚠️ Gagal me-load aset NLP pembantu lokal: {e}")

# =========================================================================
# 3. HELPER UNTUK MEMBACA FILE DATABASE & QUERY JSON
# =========================================================================

db_penerimaan, query_map_penerimaan = load_info_penerimaan_mahasiswa()
db_akademik, query_map_akademik = load_info_kurikulum_matkul()
db_admin, query_map_admin = load_layanan_administrasi()
db_profil, query_map_profil = load_info_prodi_alumni()
db_fasilitas, query_map_fasilitas = load_fasilitas_elektro()
db_beasiswa, query_map_beasiswa = load_info_beasiswa()
db_dosen, query_map_dosen = load_info_dosen()
db_konsentrasi, query_map_konsentrasi = load_info_konsentrasi()
db_kp, query_map_kp = load_info_kp_magang()
db_praktikum, query_map_praktikum = load_info_praktikum()
db_jurnal, query_map_jurnal = load_jurnal_publikasi()
db_lab, query_map_lab = load_lab_elektro()
db_organisasi, query_map_organisasi = load_organisasi_mahasiswa()
db_ta, query_map_ta = load_tugas_akhir()

# =========================================================================
# 4. ENDPOINT API UTAMA CHATBOT
# =========================================================================
@app.route('/api/chatbot', methods=['POST'])
def chatbot_endpoint():
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"status": "error", "reply": "Format JSON tidak valid atau key 'message' hilang."}), 400
        
    user_message = data['message']
    
    cleaned_message = clean_text_complete(user_message)

    if not cleaned_message.strip():
        return jsonify({
            "status": "success",
            "intent": "unknown",
            "reply": "Maaf, pesan Anda terlalu singkat atau tidak mengandung kata kunci akademik."
        })

    sequences = tokenizer.texts_to_sequences([cleaned_message])
    padded = pad_sequences(sequences, maxlen=25, padding='pre', truncating='post') 
    
    predictions = model.predict(padded)
    intent_idx = predictions.argmax(axis=-1)[0]
    predicted_intent = classes_blank[intent_idx]
    confidence_score = float(predictions[0][intent_idx])

    # Logika Pengarah Jawaban Berdasarkan Hasil Gabungan Intent (Threshold 50%)
    if confidence_score < 0.50:
        reply = "Maaf, saya kurang memahami pertanyaan Anda terkait Teknik Elektro. Bisa tolong diperjelas?"
    else:
        # Panggil fungsi dari file helpers masing-masing
        if predicted_intent == "info_kurikulum_matkul":
            reply = get_info_kurikulum_matkul_response(user_message, db_akademik, query_map_akademik)
            
        elif predicted_intent == "layanan_administrasi":
            reply = get_layanan_administrasi_response(user_message, db_admin, query_map_admin)
            
        elif predicted_intent == "info_prodi_alumni":
            reply = get_info_prodi_alumni_response(user_message, db_profil, query_map_profil)

        elif predicted_intent == "fasilitas_elektro":
            reply = get_fasilitas_elektro_response(user_message, db_fasilitas, query_map_fasilitas)
        
        elif predicted_intent == "info_beasiswa":
            reply = get_info_beasiswa_response(user_message, db_beasiswa, query_map_beasiswa)
        
        elif predicted_intent == "info_dosen":
            reply = get_info_dosen_response(user_message, db_dosen, query_map_dosen)

        elif predicted_intent == "info_konsentrasi":
            reply = get_info_konsentrasi_response(user_message, db_konsentrasi, query_map_konsentrasi)

        elif predicted_intent == "info_kp_magang":
            reply = get_info_kp_magang_response(user_message, db_kp, query_map_kp)

        elif predicted_intent == "info_penerimaan_mahasiswa":
            reply = get_info_penerimaan_mahasiswa_response(user_message, db_penerimaan, query_map_penerimaan)

        elif predicted_intent == "info_praktikum":
            reply = get_info_praktikum_response(user_message, db_praktikum, query_map_praktikum)

        elif predicted_intent == "jurnal_publikasi":
            reply = get_jurnal_publikasi_response(user_message, db_jurnal, query_map_jurnal)
        
        elif predicted_intent == "lab_elektro":
            reply = get_lab_elektro_response(user_message, db_lab, query_map_lab)

        elif predicted_intent == "organisasi_mahasiswa":
            reply = get_organisasi_mahasiswa_response(user_message, db_organisasi, query_map_organisasi)

        elif predicted_intent == "tugas_akhir":
            reply = get_tugas_akhir_response(user_message, db_ta, query_map_ta)
        
        else:
            reply = f"Intent [{predicted_intent}] terdeteksi ({confidence_score*100:.1f}%), tetapi penanganan database belum dipasang."

    return jsonify({
        "status": "success",
        "intent": predicted_intent,
        "confidence": confidence_score,
        "reply": reply,
        "pesan": cleaned_message
    })

if __name__ == '__main__':
    import os
    # Cloud server akan menentukan port sendiri via os.environ
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)