import json
import os

def load_info_kurikulum_matkul():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__)) 
        base_dir = os.path.dirname(current_dir) 
        
        path_db = os.path.join(base_dir, 'data', 'database_info_kurikulum_matkul.json')
        path_query = os.path.join(base_dir, 'data', 'query_info_kurikulum_matkul.json')
        
        with open(path_db, 'r', encoding='utf-8') as f:
            db = json.load(f)
        with open(path_query, 'r', encoding='utf-8') as f:
            query_map = json.load(f)
            
        return db, query_map
    except FileNotFoundError as e:
        print(f"⚠️ Gagal memuat file JSON info_kurikulum_matkul. Error: {e}")
        return {}, {}

def get_info_kurikulum_matkul_response(text_input, db, query_map):
    # Validasi awal load file
    if not db or not query_map:
        return "Sistem sedang maintenance, database kurikulum dan mata kuliah gagal dimuat."

    text_input = text_input.lower().strip()
    root = db.get("info_kurikulum_matkul", {})
    curr_info = root.get("curriculum_info", {})
    faq_info = root.get("general_faq", {})
    courses_db = root.get("courses_database", {})

    # 1. Skenario A: Cek FAQ & Info Umum Kurikulum (OBE, Alasan, Roadmap Tahunan)
    for key, keywords in query_map.get('curriculum_general_intents', {}).items():
        if any(k in text_input for k in keywords):
            data = curr_info.get(key, {})
            judul = data.get('judul', key.replace('_', ' ').title())
            
            # Khusus alur studi / roadmap, kita print semua isinya dari tahun 1-4
            if key == "alur_studi":
                output = f"🗺️ **{judul}**\n\n"
                output += f"{data.get('tahun_1', '')}\n\n"
                output += f"{data.get('tahun_2', '')}\n\n"
                output += f"{data.get('tahun_3', '')}\n\n"
                output += f"{data.get('tahun_4', '')}"
                return output
            
            # Untuk kurikulum & alasan kurikulum
            nama_sub = data.get('nama', data.get('poin_utama', ''))
            deskripsi_sub = data.get('deskripsi', data.get('penjelasan', ''))
            struktur_sub = data.get('struktur', '')
            
            output = f"📚 **{nama_sub}**\n\n{deskripsi_sub}\n\n"
            if struktur_sub:
                output += f"{struktur_sub}"
            return output.strip()

    # 2. Skenario B: Cek Aturan Prasyarat Penting
    for key, keywords in query_map.get('curriculum_rules', {}).items():
        if any(k in text_input for k in keywords):
            return faq_info.get(key, "Informasi aturan akademik tidak ditemukan.")

    # 3. Skenario C: Cek Profil Detil Mata Kuliah Spesifik
    found_course_key = None
    for key, keywords in query_map.get('course_names', {}).items():
        if any(k in text_input for k in keywords):
            found_course_key = key
            break

    if found_course_key:
        course = courses_db.get(found_course_key, {})
        nama_matkul = course.get('nama', found_course_key.replace('_', ' ').title())
        
        # Susun cetak tebal markdown agar di-render estetik oleh Marked.js di Laravel
        info_matkul = f"📘 **Mata Kuliah: {nama_matkul}**\n\n"
        info_matkul += f"▪️ **Bobot**: {course.get('sks', '-')} SKS\n"
        info_matkul += f"▪️ **Semester**: {course.get('semester', '-')} | **Sifat**: {course.get('jenis', '-').replace('_', ' ').title()}\n"
        info_matkul += f"▪️ **Rumpun/Konsentrasi**: {course.get('konsentrasi', '-').upper()}\n"
        info_matkul += f"▪️ **Praktikum**: {'YAP (Ada Praktikum Laboratorium)' if course.get('praktikum') else 'Tidak Ada Praktikum'}\n"
        info_matkul += f"▪️ **Dosen Pengampu**: {', '.join(course.get('dosen', []))}\n"
        info_matkul += f"▪️ **Metode Pembelajaran**: {course.get('metode', '-')}\n"
        info_matkul += f"▪️ **Sistem Penilaian**: {course.get('penilaian', '-')}\n"
        info_matkul += f"📌 **Deskripsi Matkul**:\n_{course.get('deskripsi', '-')}_"
        return info_matkul

    # 4. Fallback jika user mengetik kata kunci kurikulum yang terlalu buram
    return ("Sistem mendeteksi kategori Kurikulum & Basis Data Mata Kuliah.\n"
            "Silakan ketik nama matkul secara spesifik untuk melihat detail SKS dan dosennya (Contoh: 'Info matkul alpro', 'Kecerdasan Buatan berapa SKS', atau 'Peta jalan semester 1').")
