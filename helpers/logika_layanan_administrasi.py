import json
import os
def load_layanan_administrasi():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_layanan_administrasi.json')
        path_query = os.path.join(base_dir, 'data', 'query_layanan_administrasi.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON layanan_administrasi. Error: {e}")
        return {}, {}

def get_layanan_administrasi_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database administrasi & kontak gagal dimuat."

    text_input = text_input.lower()
    root = db.get("layanan_administrasi_kontak", {})
    contacts_db = root.get("contacts", {})

    # =========================================================================
    # KELOMPOK 1: DETEKSI KONTAK & KOORDINATOR
    # =========================================================================
    
    # 1. Kontak Dosen Personal
    if any(k in text_input for k in query_map["contact_intents"]["dosen_personal"]):
        for key, info in contacts_db.get("daftar_kontak_dosen", {}).items():
            if key.replace("_", " ") in text_input:
                return (f"📞 **Kontak Personal Dosen:**\n"
                        f"Nama: {info['nama_lengkap']}\n"
                        f"WhatsApp: {info['wa']}\n"
                        f"Email: {info['email']}\n"
                        f"Posisi: {info['ruangan']}\n\n"
                        f"*Catatan: Hubungi dengan sopan pada jam kerja.*")

    # 2. Kontak Koordinator Struktural
    if "kp" in text_input and any(k in text_input for k in query_map["contact_intents"]["koordinator_kp"]):
        kp = contacts_db.get("koordinator", {}).get("kp", {})
        return f"📌 **{kp.get('jabatan')}**\nDosen: {kp.get('nama_dosen')}\nKontak: {kp.get('info_kontak')}"
        
    if any(k in text_input for k in ["ta", "skripsi", "tugas akhir"]) and any(k in text_input for k in query_map["contact_intents"]["koordinator_ta"]):
        ta = contacts_db.get("koordinator", {}).get("ta", {})
        return f"📌 **{ta.get('jabatan')}**\nDosen: {ta.get('nama_dosen')}\nKontak: {ta.get('info_kontak')}"

    if "mbkm" in text_input and any(k in text_input for k in query_map["contact_intents"]["koordinator_mbkm"]):
        mbkm = contacts_db.get("koordinator", {}).get("mbkm", {})
        return f"📌 **{mbkm.get('jabatan')}**\nDosen: {mbkm.get('nama_dosen')}\nKontak: {mbkm.get('info_kontak')}"

    # 3. Info Kontak TU Umum
    if any(k in text_input for k in query_map["contact_intents"]["tu_general"]):
        info = root.get("general_info", {})
        tu = contacts_db.get("admin_tu", {})
        return (f"🏢 **{tu.get('nama')}**\n"
                f"📍 Lokasi: {tu.get('lokasi')}\n"
                f"🕒 {info.get('jam_layanan')}\n"
                f"🟢 WhatsApp: {tu.get('wa')}\n"
                f"📩 {info.get('email_resmi')}")

    # =========================================================================
    # KELOMPOK 2: LOGIKA PENANGANAN SEKTOR KRS (KRS SERVICES)
    # =========================================================================
    found_krs_key = None
    for key, keywords in query_map.get('krs_names', {}).items():
        if any(k in text_input for k in keywords):
            found_krs_key = key
            break

    if found_krs_key:
        krs_data = root.get("krs_services", {}).get(found_krs_key, {})
        nama_krs = krs_data.get('nama', 'Info KRS')
        
        # Cek aspek spesifik topik krs
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break
                
        if found_topic_key and found_topic_key in krs_data:
            return f"📝 **{nama_krs} ({found_topic_key.capitalize()})**:\n{krs_data[found_topic_key]}"
            
        # Tampilkan resume full info jika tidak minta topik mendalam
        all_krs_info = f"📝 **{nama_krs}**\n"
        for sub_key, sub_val in krs_data.items():
            if sub_key != "nama":
                all_krs_info += f"▪️ {sub_key.replace('_', ' ').capitalize()}:\n{sub_val}\n"
        return all_krs_info

    # =========================================================================
    # KELOMPOK 3: LOGIKA PERIZINAN/LAYANAN SURAT (SERVICES)
    # =========================================================================
    found_service_key = None
    for key, keywords in query_map.get('service_names', {}).items():
        if any(k in text_input for k in keywords):
            found_service_key = key
            break

    if found_service_key:
        service_data = root.get("services", {}).get(found_service_key, {})
        nama_layanan = service_data.get('nama')

        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in service_data:
            return f"📄 **{nama_layanan} ({found_topic_key.capitalize()})**:\n{service_data[found_topic_key]}"
        
        all_info = f"📄 **{nama_layanan}**\n"
        for sub_key, sub_val in service_data.items():
            if sub_key != "nama":
                all_info += f"▪️ {sub_key.replace('_', ' ').capitalize()}:\n{sub_val}\n"
        return all_info

    # =========================================================================
    # KELOMPOK 4: DEFAULT FALLBACK
    # =========================================================================
    return ("Sistem mendeteksi kategori Administrasi Pelayanan & Kontak.\n"
            "Anda bisa menanyakan seputar KRS (perwalian, aturan SKS), kontak dosen/koordinator, atau "
            "prosedur surat (cuti, wisuda, legalisir).")