import json
import os

def load_info_beasiswa():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_beasiswa.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_beasiswa.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_beasiswa. Error: {e}")
        return {}, {}

def get_info_beasiswa_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database beasiswa gagal dimuat."

    text_input = text_input.lower()
    root = db.get("scholarships_info", {})

    # --- 1. DETEKSI SKENARIO A: GENERAL FAQ BEASISWA ---
    for key, keywords in query_map.get('faq_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"💡 **{judul}:**\n{root.get('general_faq', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: KATEGORI BEASISWA ---
    for key, keywords in query_map.get('category_intents', {}).items():
        if any(k in text_input for k in keywords):
            return root.get('categories', {}).get(key)

    # --- 3. DETEKSI SKENARIO C: DETAIL NAMA BEASISWA SPESIFIK ---
    found_scholarship_key = None
    for key, keywords in query_map.get('scholarship_names', {}).items():
        if any(k in text_input for k in keywords):
            found_scholarship_key = key
            break

    if found_scholarship_key:
        s_data = root.get("scholarships", {}).get(found_scholarship_key, {})
        nama_beasiswa = s_data.get('nama', 'Beasiswa')

        # Cek aspek topik spesifik (syarat, dokumen, waktu, dll)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in s_data:
            return f"🏅 **{nama_beasiswa} ({found_topic_key.capitalize()})**:\n{s_data[found_topic_key]}"
        
        # Tampilkan resume full info beasiswa jika pertanyaannya makro (contoh: "info kip kuliah")
        all_info = f"🏅 **{nama_beasiswa}**\n_{s_data.get('deskripsi', '')}_\n\n"
        for sub_key, sub_val in s_data.items():
            if sub_key not in ["nama", "deskripsi"]:
                all_info += f"▪️ **{sub_key.replace('_', ' ').title()}**:\n{sub_val}\n\n"
        return all_info.strip()

    # --- 4. FALLBACK SKENARIO D ---
    return ("Sistem mendeteksi kategori Informasi Beasiswa.\n"
            "Anda bisa menanyakan syarat beasiswa spesifik (KIP-K, Djarum, Bank Indonesia, PPA), "
            "kategori kelompok beasiswa, tips wawancara, dokumen wajib, atau prosedur pendaftaran.")