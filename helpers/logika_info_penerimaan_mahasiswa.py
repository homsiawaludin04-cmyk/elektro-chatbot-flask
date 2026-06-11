import json
import os

def load_info_penerimaan_mahasiswa():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_penerimaan_mahasiswa.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_penerimaan_mahasiswa.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_penerimaan_mahasiswa. Error: {e}")
        return {}, {}

def get_info_penerimaan_mahasiswa_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database penerimaan mahasiswa baru gagal dimuat."

    text_input = text_input.lower()
    root = db.get("admission_info", {})

    # --- 1. DETEKSI SKENARIO A: GENERAL FAQ SELEKSI MASUK ---
    for key, keywords in query_map.get('faq_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"ℹ️ **{judul}:**\n{root.get('general_faq', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: SPESIFIK JALUR MASUK (SNBP/SNBT/MANDIRI) ---
    found_track_key = None
    for key, keywords in query_map.get('track_names', {}).items():
        if any(k in text_input for k in keywords):
            found_track_key = key
            break

    if found_track_key:
        track_data = root.get("tracks", {}).get(found_track_key, {})
        nama_jalur = track_data.get('nama', 'Jalur Seleksi')

        # Cek aspek topik spesifik (syarat, alur, jadwal, biaya, dokumen, sistem)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in track_data:
            judul_topik = found_topic_key.replace("_", " ").title()
            return f"ℹ️ **{nama_jalur} ({judul_topik})**:\n{track_data[found_topic_key]}"
        
        # Tampilkan resume full info jalur jika pertanyaannya makro (contoh: "bagaimana jalur snbt")
        all_info = f"ℹ️ **{nama_jalur}**\n_{track_data.get('deskripsi', '')}_\n\n"
        for sub_key, sub_val in track_data.items():
            if sub_key not in ["nama", "deskripsi"]:
                all_info += f"▪️ **{sub_key.replace('_', ' ').title()}**:\n{sub_val}\n\n"
        return all_info.strip()

    # --- 3. FALLBACK SKENARIO C ---
    return ("Sistem mendeteksi kategori Penerimaan Mahasiswa Baru (PMB).\n"
            "Anda bisa menanyakan detail jalur masuk spesifik (SNBP, SNBT, SMMPTN-Barat, Mandiri Untirta), "
            "persyaratan, alur prosedur pendaftaran, jadwal, info biaya, serta berkas/dokumen wajib.")