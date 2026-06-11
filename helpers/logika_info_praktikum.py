import json
import os

def load_info_praktikum():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_praktikum.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_praktikum.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_praktikum. Error: {e}")
        return {}, {}

def get_info_praktikum_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database praktikum gagal dimuat."

    text_input = text_input.lower()
    root = db.get("praktikum_data", {})

    # --- 1. DETEKSI COCOK KEYWORD INTENT ---
    found_key = None
    for key, keywords in query_map.get('praktikum_intents', {}).items():
        if any(k in text_input for k in keywords):
            found_key = key
            break

    if found_key:
        # Pengecekan sub-kondisi jika mahasiswa bertanya spesifik rumpun peminatan
        if found_key in ["praktikum_ktk", "praktikum_kst", "praktikum_kik"]:
            # Potong string untuk mengambil key asli di database ("ktk", "kst", "kik")
            sub_key = found_key.split("_")[1] 
            data_peminatan = root.get("details", {}).get("praktikum_konsentrasi", {})
            
            return data_peminatan.get(sub_key, "Informasi praktikum sub-konsentrasi belum terkonfigurasi.")

        # Kondisi default untuk topik praktikum umum (jadwal, aslab, dll)
        data_item = root.get("details", {}).get(found_key, {})
        nama_topik = data_item.get('nama', 'Informasi Praktikum')
        info_teks = data_item.get('info', '')
        
        # Jika user nanya "praktikum konsentrasi" secara umum tanpa menyebut KTK/KST/KIK
        if found_key == "praktikum_konsentrasi":
            # Gabungkan info dasar + list ringkas dari ktk, kst, kik sebagai overview
            info_teks += f"\n\n{data_item.get('ktk')}\n\n{data_item.get('kst')}\n\n{data_item.get('kik')}"
            
        return f"🥽 **{nama_topik}**:\n{info_teks}"

    # --- 2. FALLBACK ---
    fallback_text = root.get("fallback", "Info praktikum mencakup jadwal, syarat, pendaftaran, dan nilai.")
    return f"Sistem mendeteksi kategori Praktikum & Laboratorium.\n\n{fallback_text}"