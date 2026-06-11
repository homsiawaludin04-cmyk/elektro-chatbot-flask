import json
import os

def load_organisasi_mahasiswa():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_organisasi_mahasiswa.json')
        path_query = os.path.join(base_dir, 'data', 'query_organisasi_mahasiswa.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON organisasi_mahasiswa. Error: {e}")
        return {}, {}

def get_organisasi_mahasiswa_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database organisasi mahasiswa gagal dimuat."

    text_input = text_input.lower()
    root = db.get("organizations_info", {})

    # --- 1. DETEKSI SKENARIO A: KEGIATAN & PROKER (ACTIVITIES) ---
    for key, keywords in query_map.get('activity_intents', {}).items():
        if any(k in text_input for k in keywords):
            act_data = root.get("activities", {}).get(key, {})
            return f"⚡ **{act_data.get('nama')}:**\n{act_data.get('info')}"

    # --- 2. DETEKSI SKENARIO B: SPESIFIK ORGANISASI (HME / URC) ---
    found_org_key = None
    for key, keywords in query_map.get('org_names', {}).items():
        if any(k in text_input for k in keywords):
            found_org_key = key
            break

    if found_org_key:
        org_data = root.get("organizations", {}).get(found_org_key, {})
        nama_org = org_data.get('nama', 'Organisasi')

        # Cek aspek topik spesifik (deskripsi, divisi, lokasi, kahim/ketua)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        # Penyeimbang key jika user nanya ketua URC (di JSON key-nya 'ketua', di himpunan 'kahim')
        if found_topic_key == "kahim" and "ketua" in org_data:
            found_topic_key = "ketua"

        # Intersepsi tambahan khusus untuk fokus kegiatan URC
        if found_org_key == "urc" and "fokus" in text_input:
            found_topic_key = "fokus_kegiatan"

        if found_topic_key and found_topic_key in org_data:
            judul_topik = found_topic_key.replace("_", " ").title()
            return f"⚡ **{nama_org} ({judul_topik})**:\n{org_data[found_topic_key]}"
        
        # Tampilkan resume full info jika pertanyaannya makro (contoh: "apa itu urc" atau "info hme")
        all_info = f"⚡ **{nama_org}**\n_{org_data.get('deskripsi', '')}_\n\n"
        for sub_key, sub_val in org_data.items():
            if sub_key not in ["nama", "deskripsi"]:
                all_info += f"▪️ **{sub_key.replace('_', ' ').title()}**:\n{sub_val}\n\n"
        return all_info.strip()

    # --- 3. FALLBACK SKENARIO C ---
    return ("Sistem mendeteksi kategori Organisasi Kemahasiswaan Teknik Elektro.\n"
            "Anda bisa menanyakan seputar profil HME (Himpunan Mahasiswa Elektro), komunitas riset URC (Untirta Robotic Club), "
            "info pendaftaran pengurus/anggota (Oprec), kegiatan LDK/Kaderisasi, serta program kerja unggulan.")