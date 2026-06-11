import json
import os

def load_jurnal_publikasi():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_jurnal_publikasi.json')
        path_query = os.path.join(base_dir, 'data', 'query_jurnal_publikasi.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON jurnal_publikasi. Error: {e}")
        return {}, {}

def get_jurnal_publikasi_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database jurnal & publikasi gagal dimuat."

    text_input = text_input.lower()
    root = db.get("publications_info", {})

    # --- 1. DETEKSI SKENARIO A: GENERAL FAQ PUBLIKASI ---
    for key, keywords in query_map.get('faq_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"📖 **{judul}:**\n{root.get('general_faq', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: PANDUAN SUBMISI / TEMPLATE (GUIDELINES) ---
    for key, keywords in query_map.get('guideline_intents', {}).items():
        if any(k in text_input for k in keywords):
            g_data = root.get("guidelines", {}).get(key, {})
            return f"📖 **{g_data.get('nama')}**:\n{g_data.get('info')}"

    # --- 3. DETEKSI SKENARIO C: DETAIL JURNAL SPESIFIK (JURNAL VOLT) ---
    found_journal_key = None
    for key, keywords in query_map.get('journal_names', {}).items():
        if any(k in text_input for k in keywords):
            found_journal_key = key
            break

    if found_journal_key:
        j_data = root.get("journals", {}).get(found_journal_key, {})
        nama_jurnal = j_data.get('nama', 'Jurnal Ilmiah')

        # Cek aspek topik spesifik (scope atau link website)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in j_data:
            judul_topik = found_topic_key.replace("_", " ").title()
            return f"📖 **{nama_jurnal} ({judul_topik})**:\n{j_data[found_topic_key]}"
        
        # Tampilkan resume full info jurnal jika pertanyaannya makro (contoh: "info jurnal volt")
        all_info = f"📖 **{nama_jurnal}**\n\n"
        all_info += f"▪️ **Deskripsi:**\n{j_data.get('deskripsi', '-')}\n\n"
        all_info += f"▪️ **Scope/Cakupan:**\n{j_data.get('scope', '-')}\n\n"
        all_info += f"▪️ **Website OJS:**\n{j_data.get('link', '-')}"
        return all_info

    # --- 4. FALLBACK SKENARIO D ---
    return ("Sistem mendeteksi kategori Jurnal & Publikasi Ilmiah.\n"
            "Anda bisa menanyakan seputar profil Jurnal VOLT Untirta, alur submit OJS, "
            "download template format penulisan, info LoA, biaya publikasi, hingga batas similarity Turnitin.")