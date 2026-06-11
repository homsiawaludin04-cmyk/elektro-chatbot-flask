import json
import os

def load_info_kp_magang():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_kp_magang.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_kp_magang.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_kp_magang. Error: {e}")
        return {}, {}

def get_info_kp_magang_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database KP dan Magang gagal dimuat."

    text_input = text_input.lower()
    root = db.get("kp_magang_info", {})

    # --- 1. DETEKSI SKENARIO A: INFORMASI UMUM / PERBEDAAN (GENERAL) ---
    for key, keywords in query_map.get('general_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"📌 **{judul}:**\n{root.get('general', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: SUB KATEGORI SPESIFIK (KP DAN MAGANG) ---
    found_sub_key = None
    for key, keywords in query_map.get('sub_categories', {}).items():
        if any(k in text_input for k in keywords):
            found_sub_key = key
            break

    # Jika mahasiswa nanya topik spesifik di dalam kelompok KP atau Magang
    if found_sub_key:
        sub_data = root.get(found_sub_key, {})
        nama_layanan = sub_data.get('nama', 'Info')

        # Cek aspek topik spesifik (syarat, prosedur, waktu, dll)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in sub_data:
            return f"📌 **{nama_layanan} ({found_topic_key.capitalize()})**:\n{sub_data[found_topic_key]}"
        
        # Tampilkan resume full info jika pertanyaannya global (contoh: "bagaimana aturan kp")
        all_info = f"📌 **{nama_layanan}**\n\n"
        for sub_key, sub_val in sub_data.items():
            if sub_key != "nama":
                all_info += f"▪️ **{sub_key.replace('_', ' ').title()}**:\n{sub_val}\n\n"
        return all_info.strip()

    # --- 3. FALLBACK SKENARIO C ---
    return ("Sistem mendeteksi kategori Kerja Praktik (KP) & Magang.\n"
            "Anda bisa menanyakan syarat KP, alur prosedur Magang MBKM, aturan konversi 20 SKS, "
            "perbedaan KP vs Magang, rekomendasi perusahaan, hingga persyaratan daftar seminar KP.")