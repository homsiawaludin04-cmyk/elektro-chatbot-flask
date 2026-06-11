import json
import os

def load_info_konsentrasi():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_konsentrasi.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_konsentrasi.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_konsentrasi. Error: {e}")
        return {}, {}

def get_info_konsentrasi_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database konsentrasi gagal dimuat."

    text_input = text_input.lower()
    root = db.get("concentrations_info", {})

    # --- 1. DETEKSI SKENARIO A: INFORMASI UMUM / PERBEDAAN (GENERAL) ---
    for key, keywords in query_map.get('general_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"🔌 **{judul}:**\n{root.get('general', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: DETAIL KONSENTRASI SPESIFIK (KTK/KST/KIK) ---
    found_concentration_key = None
    for key, keywords in query_map.get('concentration_names', {}).items():
        if any(k in text_input for k in keywords):
            found_concentration_key = key
            break

    if found_concentration_key:
        c_data = root.get("concentrations", {}).get(found_concentration_key, {})
        nama_konsentrasi = c_data.get('nama', 'Konsentrasi Elektro')

        # Cek aspek topik spesifik (definisi, fokus, matkul, prospek)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in c_data:
            return f"🔌 **{nama_konsentrasi} ({found_topic_key.capitalize()})**:\n{c_data[found_topic_key]}"
        
        # Tampilkan resume profil lengkap konsentrasi jika pertanyaannya global (contoh: "jelaskan peminatan ktk")
        all_info = f"🔌 **{nama_konsentrasi}**\n\n"
        all_info += f"▪️ **Definisi:**\n{c_data.get('definisi', '-')}\n\n"
        all_info += f"▪️ **Fokus Utama:**\n{c_data.get('fokus', '-')}\n\n"
        all_info += f"▪️ **Mata Kuliah Utama:**\n{c_data.get('matkul', '-')}\n\n"
        all_info += f"▪️ **Prospek Karir Lulusan:**\n{c_data.get('prospek', '-')}"
        return all_info

    # --- 3. FALLBACK SKENARIO C ---
    return ("Sistem mendeteksi kategori Peminatan / Konsentrasi Studi.\n"
            "Anda bisa menanyakan detail peminatan spesifik (KTK, KST, atau KIK), "
            "perbedaan antar konsentrasi, daftar mata kuliah peminatan, atau tips memilih konsentrasi yang cocok.")