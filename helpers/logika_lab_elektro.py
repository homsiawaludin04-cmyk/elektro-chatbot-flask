import json
import os

def load_lab_elektro():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_lab_elektro.json')
        path_query = os.path.join(base_dir, 'data', 'query_lab_elektro.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON lab_elektro. Error: {e}")
        return {}, {}

def get_lab_elektro_response(text_input, db, query_map):
    if not db or not query_map:
        return "Sistem sedang maintenance, database laboratorium gagal dimuat."

    text_input = text_input.lower()
    root = db.get("labs_info", {})

    # --- 1. DETEKSI SKENARIO A: ATURAN UMUM / PROSEDUR LAB (GENERAL) ---
    for key, keywords in query_map.get('general_intents', {}).items():
        if any(k in text_input for k in keywords):
            judul = key.replace("_", " ").title()
            return f"🔬 **{judul}:**\n{root.get('general', {}).get(key)}"

    # --- 2. DETEKSI SKENARIO B: DETAIL LAB PRAKTIKUM MAHASISWA (STUDENT LABS) ---
    found_student_lab = None
    for key, keywords in query_map.get('lab_names', {}).items():
        if any(k in text_input for k in keywords):
            found_student_lab = key
            break

    if found_student_lab:
        lab_data = root.get("student_labs", {}).get(found_student_lab, {})
        nama_lab = lab_data.get('nama', 'Laboratorium')

        # Cek aspek topik spesifik (lokasi, fokus, alat_utama)
        found_topic_key = None
        for t_key, t_keywords in query_map.get('topics', {}).items():
            if any(k in text_input for k in t_keywords):
                found_topic_key = t_key
                break

        if found_topic_key and found_topic_key in lab_data:
            judul_topik = found_topic_key.replace("_", " ").title()
            return f"🔬 **{nama_lab} ({judul_topik})**:\n{lab_data[found_topic_key]}"
        
        # Tampilkan resume full info lab praktikum jika pertanyaannya makro
        all_info = f"🔬 **{nama_lab}**\n"
        all_info += f"▪️ Lokasi: {lab_data.get('lokasi', '-')}\n"
        all_info += f"▪️ Fokus Praktikum: {lab_data.get('fokus', '-')}\n"
        all_info += f"▪️ Peralatan Utama: {lab_data.get('alat_utama', '-')}\n"
        all_info += f"▪️ Kepala Lab: {lab_data.get('kepala_lab', '-')}"
        return all_info

    # --- 3. DETEKSI SKENARIO C: DETAIL LAB RISET DOSEN / TA (RESEARCH LABS) ---
    found_research_lab = None
    for key, keywords in query_map.get('research_names', {}).items():
        if any(k in text_input for k in keywords):
            found_research_lab = key
            break

    if found_research_lab:
        r_data = root.get("research_labs", {}).get(found_research_lab, {})
        nama_riset = r_data.get('nama', 'Laboratorium Riset')

        all_r_info = f"🧪 **{nama_riset}**\n"
        all_r_info += f"▪️ Fokus Penelitian: {r_data.get('fokus', '-')}\n"
        all_r_info += f"▪️ Hak Akses: {r_data.get('akses', '-')}"
        return all_r_info

    # --- 4. FALLBACK SKENARIO D ---
    return ("Sistem mendeteksi kategori Laboratorium & Fasilitas Alat.\n"
            "Anda bisa menanyakan info lab praktikum (Dasel, Telkom, Kendali, Power, Komputer), "
            "lab riset (EBT, Sistem Cerdas, Siber), tata tertib, aturan aslab, atau alur peminjaman alat lab.")