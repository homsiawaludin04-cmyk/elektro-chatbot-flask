import os
import re
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.utils.class_weight import compute_class_weight

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, Embedding, Bidirectional, LSTM, Dropout, Dense
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.utils import to_categorical 
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

print("🚀 Memulai Pipeline Training Kilat Lokal...")
nama_file_clean = 'dataset_siap_training.csv'

if not os.path.exists(nama_file_clean):
    print(f"⚠️ Error: File '{nama_file_clean}' tidak ditemukan!")
    print("Silakan jalankan script 'clean_dataset.py' terlebih dahulu!")
    exit()

# Langsung membaca data hasil cleaning Sastrawi
df = pd.read_csv(nama_file_clean)
df['text_clean'] = df['text_clean'].astype(str) # Pastikan string aman
print("✅ Memuat data bersih instan tanpa repot stemming ulang!")
# =========================================================================
# LABEL ENCODING
# =========================================================================
label_encoder = LabelEncoder()
df['label'] = label_encoder.fit_transform(df['intent'])

num_classes = len(label_encoder.classes_)

y = to_categorical(df['label'], num_classes=num_classes)

#label-integer
class_weights = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(df['label']),
    y=df['label']
)

class_weight_dict = dict(enumerate(class_weights))
print("Bobot kelas global awal:", class_weight_dict)

# simpan label encoder
with open('label_encoder_py.pkl', 'wb') as f:
    pickle.dump(label_encoder, f)

# =========================================================================
# TOKENIZER
# =========================================================================
MAX_WORDS = 5000   # batas vocab
MAX_LEN = 25       # panjang padding (hasil analisis data)

pertanyaan = df['text_clean'].values

tokenizer = Tokenizer(
    num_words=MAX_WORDS,
    oov_token='<OOV>'
)

tokenizer.fit_on_texts(pertanyaan)

# simpan tokenizer
with open('tokenizer_py.pkl', 'wb') as f:
    pickle.dump(tokenizer, f)

# ubah teks → sequence
sequences = tokenizer.texts_to_sequences(pertanyaan)

# padding
X = pad_sequences(
    sequences,
    maxlen=MAX_LEN,
    padding='pre',
    truncating='post'
)

# =========================================================================
# SPLIT DATA & CLASS WEIGHTS (Persis Colab)
# =========================================================================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=df['label']
)
# =========================================================================
# MODEL LSTM
# =========================================================================
EMBEDDING_DIM = 128

model = Sequential([
    Input(shape=(MAX_LEN,)),
    Embedding(MAX_WORDS, 128),
    Bidirectional(LSTM(64)),
    Dropout(0.4),
    Dense(64, activation='relu'),
    Dense(num_classes, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()
# =========================================================================
# TRAINING MODEL
# =========================================================================
# Callbacks
from sklearn.utils import class_weight
import numpy as np
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

es = EarlyStopping(
    monitor='val_loss',
    mode='min',
    verbose=1,
    patience=15,
    restore_best_weights=True
)

# Simpan model terbaik saja
mc = ModelCheckpoint(
    'chatbot_model_terbaik.h5',
    monitor='val_accuracy',
    mode='max',
    verbose=1,
    save_best_only=True
)

# Class Weights
if len(y_train.shape) > 1 and y_train.shape[1] > 1:
    y_integers = np.argmax(y_train, axis=1)
else:
    y_integers = y_train

class_weights = class_weight.compute_class_weight(
    class_weight='balanced',
    classes=np.unique(y_integers),
    y=y_integers
)

class_weights_dict = dict(enumerate(class_weights))

print("Bobot kelas otomatis:", class_weights_dict)

# Training Model
history = model.fit(
    X_train, y_train,
    epochs=100,
    batch_size=16,
    validation_data=(X_test, y_test),
    class_weight=class_weights_dict,
    callbacks=[es, mc],
    verbose=1
)
print("\n🎉 Training selesai Berkas 'chatbot_model_terbaik.h5' sudah didownload!")