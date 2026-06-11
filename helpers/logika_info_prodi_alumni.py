import json
import os

def load_info_prodi_alumni():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_prodi_alumni.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_prodi_alumni.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_prodi_alumni. Error: {e}")
        return {}, {}

def get_info_prodi_alumni_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database profil & alumni gagal dimuat."

    text_input = text_input.lower()
    root = db.get("info_profil_prodi_alumni", {})

    # --- 1. DETEKSI DEFINISI UMUM (SKENARIO A) ---
    for key, keywords in query_map.get('general_intents', {}).items():
        if any(k in text_input for k in keywords):
            return f"📐 **Profil Teknik Elektro Untirta:**\n{root.get('profile_info', {}).get(key)}"

    # --- 2. DETEKSI TOPIK SPESIFIK PRODI / PEKERJAAN (SKENARIO B) ---
    for key, keywords in query_map.get('topics', {}).items():
        if any(k in text_input for k in keywords):
            # Cek apakah topik ada di dalam profile_info
            if key in root.get("profile_info", {}):
                info = root["profile_info"][key]
                judul = key.replace("_", " ").title()
                return f"📋 **{judul}:**\n{info}"
            
            # Cek apakah topik ada di dalam job_info (seperti loker, tracer study, skill)
            if key in root.get("job_info", {}):
                return root["job_info"][key]

    # --- 3. DETEKSI PROSPEK KERJA BERDASARKAN PEMINATAN (SKENARIO C) ---
    # Jika user mencari kata kunci prospek kerja yang mengarah ke peminatan tertentu
    found_field_key = None
    for key, keywords in query_map.get('prospect_fields', {}).items():
        if any(k in text_input for k in keywords):
            found_field_key = key
            break

    if found_field_key:
        try:
            p_data = root.get("prospects", {}).get(found_field_key, {})
            return (f"💼 **{p_data.get('nama')}**\n"
                    f"▪️ **Posisi/Role:** {p_data.get('posisi')}\n"
                    f"▪️ **Perusahaan Target:** {p_data.get('perusahaan')}")
        except AttributeError:
            return "Gagal memproses data spesifik prospek alumni."

    # Intersepsi jika user nanya "prospek kerja" secara global tanpa sebut peminatan
    if any(k in text_input for k in ["kerja", "prospek", "karir", "lulusan"]):
        return f"💼 **Prospek Karir Lulusan:**\n{root.get('prospects', {}).get('umum')}\n\n{root.get('job_info', {}).get('skill_lulusan_elektro')}"

    # --- 4. FALLBACK (SKENARIO D) ---
    return f"Sistem mendeteksi topik Profil & Karir.\n\n{root.get('default_fallback')}"

# --- TESTING UNIT ---
if __name__ == "__main__":
    # Isikan pemanggilan real test jika file JSON sudah ditaruh dalam satu folder:
    # db, qmap = load_profil_alumni_data()
    # print(get_profil_alumni_response("prospek kerja arus kuat", db, qmap))
    # print(get_profil_alumni_response("apa bedanya kuliah sama smk", db, qmap))
    pass