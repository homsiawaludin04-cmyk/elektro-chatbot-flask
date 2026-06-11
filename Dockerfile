# Gunakan base image Python resmi yang ringan
FROM python:3.8-slim

# Setel folder kerja di dalam container cloud
WORKDIR /app

# Salin file requirements terlebih dahulu agar proses build cepat
COPY requirements.txt .

# Install semua library Python (Flask, TensorFlow, dll.)
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh sisa file projek dari laptop ke container
COPY . .

# Buka port 7860 (Hugging Face mewajibkan aplikasi gratisan berjalan di port 7860)
EXPOSE 7860

# Jalankan perintah untuk menghidupkan Flask
CMD ["python", "app.py"]