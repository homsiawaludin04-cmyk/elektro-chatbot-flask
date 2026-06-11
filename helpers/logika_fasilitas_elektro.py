import json
import os

def load_fasilitas_elektro():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_fasilitas_elektro.json')
        path_query = os.path.join(base_dir, 'data', 'query_fasilitas_elektro.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON fasilitas_elektro. Error: {e}")
        return {}, {}

def get_fasilitas_elektro_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database fasilitas gagal dimuat."

    text_input = text_input.lower().strip()
    root = db.get("facilities_info", {})

    # 1. Cek Skenario Prosedur (Peminjaman, Kerusakan, Akses Malam)
    for key, keywords in query_map.get('procedure_intents', {}).items():
        if any(k in text_input for k in keywords):
            return root.get('general_topics', {}).get(key, 'Informasi prosedur tidak ditemukan.')

    # 2. Cek Skenario Nama Kelompok Fasilitas (Kelas, Umum, Pendukung)
    found_facility_key = None
    for key, keywords in query_map.get('facility_names', {}).items():
        if any(k in text_input for k in keywords):
            found_facility_key = key
            break

    if found_facility_key:
        f_data = root.get("stages", {}).get(found_facility_key, {})
        nama_fasilitas = f_data.get('nama', found_facility_key.replace('_', ' ').title())
        definisi_fasilitas = f_data.get('definisi', '')

        # Susun rangkuman informasi agar tercetak pakai bullet points estetik di Laravel
        all_info = f"{nama_fasilitas}\n_{definisi_fasilitas}_\n\n"
        
        for sub_key, sub_val in f_data.items():
            if sub_key not in ["nama", "definisi"]:
                judul_sub = sub_key.replace('_', ' ').title()
                all_info += f"▪️ **{judul_sub}**:\n{sub_val}\n\n"
                
        return all_info.strip()

    # 3. Fallback jika user cuma ngetik kata "fasilitas" secara acak
    return ("Sistem mendeteksi kategori Fasilitas & Prosedur Kampus.\n"
            "Anda bisa menanyakan seputar fasilitas ruang kelas, Wi-Fi, mushola, toilet, kantin, area parkir, "
            "prosedur peminjaman ruangan, alur lapor kerusakan, hingga aturan izin lembur malam.")