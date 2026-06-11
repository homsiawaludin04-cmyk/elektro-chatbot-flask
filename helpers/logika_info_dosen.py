import json
import os

def load_info_dosen():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_dosen.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_dosen.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_dosen. Error: {e}")
        return {}, {}

def get_info_dosen_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database informasi dosen gagal dimuat."

    text_input = text_input.lower().strip()
    root = db.get("dosen_info", {})

    # --- 1. DETEKSI SKENARIO A: INFORMASI AKADEMIK UMUM (SINKRON DENGAN JSON) ---
    for key, keywords in query_map.get('dosen_general_topics', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"👨‍🏫 **{judul}:**\n{root.get('general', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: PROFIL PERSONAL DOSEN SPECIFIC ---
    found_dosen_key = None
    for key, keywords in query_map.get('dosen_profiles', {}).items():
        if any(k in text_input for k in keywords):
            found_dosen_key = key
            break

    if found_dosen_key:
        d_data = root.get("profiles", {}).get(found_dosen_key, {})
        nama_lengkap = d_data.get('nama_lengkap', 'Dosen Elektro')

        # Cek aspek topik spesifik (kontak, keahlian, riset, dll)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        # Jika user ngetik spesifik, misal: "kontak pak romi"
        if found_topic_key and found_topic_key in d_data:
            info = d_data[found_topic_key]
            # Handling jika format datanya berupa list (seperti daftar mata kuliah)
            if isinstance(info, list):
                info = ", ".join(info)
            
            judul_topik = found_topic_key.replace("_", " ").title()
            return f"👨‍🏫 **{nama_lengkap}**\n📍 **{judul_topik}**: {info}"
        
        # Tampilkan resume profil lengkap dosen jika pertanyaannya global (contoh: "siapa pak masjudin")
        all_info = f"👨‍🏫 **Profil Lengkap: {nama_lengkap}**\n\n"
        all_info += f"▪️ **NIP**: {d_data.get('nip', '-')}\n"
        all_info += f"▪️ **Konsentrasi**: {d_data.get('konsentrasi', '-')} ({d_data.get('kompetensi', '-')})\n"
        all_info += f"▪️ **Bidang Keahlian**: {d_data.get('bidang_keahlian', '-')}\n"
        all_info += f"▪️ **Riset**: {d_data.get('riset', '-')}\n"
        
        # Ambil list matkul umum
        matkul = d_data.get('matkul_umum', [])
        all_info += f"▪️ **Mata Kuliah Diampu**: {', '.join(matkul) if matkul else '-'}\n"
        
        all_info += f"▪️ **Ruangan/Lokasi**: {d_data.get('lokasi', '-')}\n"
        all_info += f"▪️ **Kontak**: {d_data.get('kontak', '-')}\n"
        all_info += f"▪️ **Pengalaman Industri**: {d_data.get('pengalaman_industri', '-')}\n"
        all_info += f"📝 *Review Mahasiswa*: \"{d_data.get('review', '-')}\"\n"
        return all_info

    # --- 3. FALLBACK DETEKSI KATEGORI UTAMA DOSEN ---
    return ("Sistem mendeteksi kategori Informasi Dosen Jurusan.\n"
            "Silakan ketikkan nama dosen Teknik Elektro Untirta secara spesifik untuk melihat profilnya (Contoh: 'Pak Teguh', 'Riset pak romi', atau 'Info peran dosen wali').")