import json
import os

def load_tugas_akhir():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_tugas_akhir.json')
        path_query = os.path.join(base_dir, 'data', 'query_tugas_akhir.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON tugas_akhir. Error: {e}")
        return {}, {}

def get_tugas_akhir_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database tugas akhir gagal dimuat."

    text_input = text_input.lower().strip()
    
    root = db 

    # --- 1. DETEKSI SKENARIO A: TOPIK UMUM / AKADEMIK SKRIPSI (GENERAL TOPICS) ---
    for key, keywords in query_map.get('general_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"🎓 **{judul}:**\n{root.get('general_topics', {}).get(key, 'Informasi tidak ditemukan.')}"

    # --- 2. DETEKSI SKENARIO B: PERAN / STAKEHOLDER SKRIPSI (ROLES) ---
    for key, keywords in query_map.get('role_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"🎓 **Peran {judul}:**\n{root.get('roles', {}).get(key, 'Informasi peran tidak ditemukan.')}"

    # --- 3. DETEKSI SKENARIO C: DETAIL TAHAPAN SPESIFIK (SEMPRO / SEMHAS / SIDANG) ---
    found_stage_key = None
    for key, keywords in query_map.get('stage_names', {}).items():
        if any(k in text_input for k in keywords):
            found_stage_key = key
            break

    if found_stage_key:
        stage_data = root.get("stages", {}).get(found_stage_key, {})
        nama_tahap = stage_data.get('nama', found_stage_key.replace('_', ' ').title())

        # Ekstraksi aspek topik spesifik (syarat, alur, dokumen, revisi, dll)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        # Jalankan pengecekan spesifik jika topik (misal: syarat) ditemukan
        if found_topic_key:
            target_key = found_topic_key
            # Antisipasi jika mencari revisi pada tahap sidang akhir, alihkan ke 'pasca_sidang' sesuai struktur JSON database-mu
            if found_stage_key == "sidang" and found_topic_key == "revisi":
                target_key = "pasca_sidang"

            if target_key in stage_data:
                judul_topik = found_topic_key.replace("_", " ").title()
                return f"🎓 **{nama_tahap} ({judul_topik})**:\n{stage_data[target_key]}"
        
        # --- SAFE FALLBACK INFO RESUME TAHAPAN (Jika sub-key spesifik meleset, print semua kontennya agar tidak buntung) ---
        definisi_tahap = stage_data.get('definisi', 'Detail informasi tahapan skripsi.')
        all_info = f"🎓 **{nama_tahap}**\n_{definisi_tahap}_\n\n"
        
        has_content = False
        for sub_key, sub_val in stage_data.items():
            if sub_key not in ["nama", "definisi"]:
                has_content = True
                judul_sub = sub_key.replace('_', ' ').title()
                all_info += f"▪️ **{judul_sub}**:\n{sub_val}\n\n"
        
        if not has_content:
            all_info += "▪️ *Detail konten informasi belum tersedia di database.*"
            
        return all_info.strip()

    # --- 4. FALLBACK SKENARIO D: TOTAL GLOBAL TA ---
    return ("Sistem mendeteksi kategori Tugas Akhir & Skripsi.\n"
            "Anda bisa menanyakan seputar tahapan ujian (Sempro, Semhas, Sidang Meja Hijau), "
            "syarat kelulusan, ketentuan potong UKT 50%, aturan konversi MBKM, serta format template laporan skripsi.")