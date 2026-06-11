import os
import re
import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

print("⏳ Memulai Pipeline Pembersihan Dataset Utama...")
nama_file_csv = 'dataset_chatbot_elektro.csv'

if not os.path.exists(nama_file_csv):
    print(f"⚠️ Error: File '{nama_file_csv}' tidak ditemukan!")
    exit()

df = pd.read_csv(nama_file_csv)
print(f"✅ Dataset berhasil dimuat! Total data: {len(df)} baris.")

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
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)  
    text = re.sub(r'\s+', ' ', text)

    words = text.split()
    normalized_words = [slang_dict.get(word, word) for word in words]
    text_normalized = " ".join(normalized_words)

    text_stemmed = stemmer.stem(text_normalized) if text_normalized else ""

    final_words = [word for word in text_stemmed.split() if word not in stop_words]
    return " ".join(final_words)

print("⏳ Menjalankan text cleaning pada dataset (Mohon tunggu, sedang diproses Sastrawi)...")
df['text_clean'] = df['pertanyaan'].apply(clean_text_complete)
print("✅ Text cleaning selesai!")

df.to_csv('dataset_siap_training.csv', index=False, encoding='utf-8')
print("💾 Sukses mengekspor data matang ke file 'dataset_siap_training.csv'!")