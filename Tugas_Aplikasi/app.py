import streamlit as st
import pandas as pd
import json
from datetime import datetime
import os
import plotly.express as px
import plotly.graph_objects as go

# Konfigurasi halaman
st.set_page_config(
    page_title="Sistem",
    page_icon="💰",
    layout="wide"
)

# File untuk menyimpan data
DATA_FILE = "mahasiswa_data.json" 

# Fungsi load dan save data
def load_all_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_all_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Inisialisasi session state
if 'all_students' not in st.session_state:
    st.session_state.all_students = load_all_data()
if 'current_student' not in st.session_state:
    st.session_state.current_student = None
# Fungsi helper
def get_student_data(nim):
    if nim in st.session_state.all_students:
        return st.session_state.all_students[nim]
    return {
        "biodata": {
            "nama": "",
            "nim": nim,
            "jurusan": "",
            "semester": "",
            "angkatan": "",
            "email": "",
            "no_telp": "",
            "alamat": "",
            "nama_ortu": "",
            "no_telp_ortu": ""
        },
        "transactions": []
    }

def calculate_stats(transactions):
    pemasukan = sum([t['jumlah'] for t in transactions if t['type'] == 'pemasukan'])
    pengeluaran = sum([t['jumlah'] for t in transactions if t['type'] == 'pengeluaran'])
    saldo = pemasukan - pengeluaran
    return pemasukan, pengeluaran, saldo

def get_category_summary(transactions, trans_type):
    filtered = [t for t in transactions if t['type'] == trans_type]
    categories = {}
    for t in filtered:
        cat = t['kategori']
        if cat in categories:
            categories[cat] += t['jumlah']
        else:
            categories[cat] = t['jumlah']
    return categories

# CSS Custom
st.markdown("""
<style>
    .big-metric {
        font-size: 24px;
        font-weight: bold;
    }
    .student-card {
        padding: 20px;
        border-radius: 10px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-bottom: 20px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
    }
</style>
""", unsafe_allow_html=True)

# ===== SIDEBAR - PILIH/TAMBAH MAHASISWA =====
with st.sidebar:
    st.title("🎓 Sistem Keuangan Mahasiswa")
    st.divider()
    
    # Pilih mahasiswa existing
    if st.session_state.all_students:
        st.subheader("Pilih Mahasiswa")
        student_options = {nim: data['biodata']['nama'] or nim 
                          for nim, data in st.session_state.all_students.items()}
        
        selected = st.selectbox(
            "Mahasiswa Terdaftar",
            options=list(student_options.keys()),
            format_func=lambda x: f"{student_options[x]} ({x})"
        )
        
        if st.button("📂 Buka Data Mahasiswa", use_container_width=True):
            st.session_state.current_student = selected
            st.rerun()
    
    st.divider()
    
    # Tambah mahasiswa baru
    st.subheader("➕ Tambah Mahasiswa Baru")
    new_nim = st.text_input("NIM Mahasiswa Baru", key="new_nim_input")
    
    if st.button("Buat Profil Baru", use_container_width=True):
        if new_nim:
            if new_nim not in st.session_state.all_students:
                st.session_state.all_students[new_nim] = get_student_data(new_nim)
                st.session_state.current_student = new_nim
                save_all_data(st.session_state.all_students)
                st.success(f"✅ Profil untuk NIM {new_nim} berhasil dibuat!")
                st.rerun()
            else:
                st.warning("⚠ NIM sudah terdaftar!")
        else:
            st.error("⚠ Masukkan NIM terlebih dahulu!")
    
    st.divider()
    
    # Statistik keseluruhan
    if st.session_state.all_students:
        st.subheader("📊 Statistik Keseluruhan")
        st.metric("Total Mahasiswa", len(st.session_state.all_students))
        
        total_transactions = sum([len(data['transactions']) 
                                 for data in st.session_state.all_students.values()])
        st.metric("Total Transaksi", total_transactions)
        
        # Hapus data mahasiswa
        if st.session_state.current_student:
            st.divider()
            if st.button("🗑 Hapus Data Mahasiswa Ini", use_container_width=True, type="secondary"):
                if st.checkbox("Saya yakin ingin menghapus"):
                    del st.session_state.all_students[st.session_state.current_student]
                    save_all_data(st.session_state.all_students)
                    st.session_state.current_student = None
                    st.success("✅ Data berhasil dihapus!")
                    st.rerun()

# ===== MAIN CONTENT =====
if st.session_state.current_student is None:
    # Landing page
    st.title("💰 Selamat Datang di Sistem Keuangan Mahasiswa")
    st.markdown("""
    ### Fitur Aplikasi:
    - 📝 *Biodata Lengkap* - Simpan informasi detail mahasiswa
    - 💵 *Manajemen Pemasukan* - Catat semua sumber pendapatan
    - 💸 *Manajemen Pengeluaran* - Track semua pengeluaran
    - 📊 *Analisis & Grafik* - Visualisasi keuangan yang informatif
    - 📜 *History Lengkap* - Riwayat transaksi terperinci
    - 👥 *Multi Mahasiswa* - Kelola data banyak mahasiswa
    
    ### Cara Menggunakan:
    1. Pilih mahasiswa yang sudah ada di *sidebar kiri*
    2. Atau buat profil baru dengan memasukkan *NIM*
    3. Mulai catat transaksi keuangan Anda!
    
    ---
    
    """)
    
    if st.session_state.all_students:
        st.subheader("📋 Daftar Mahasiswa Terdaftar")
        
        for nim, data in st.session_state.all_students.items():
            nama = data['biodata']['nama'] or "Belum diisi"
            jurusan = data['biodata']['jurusan'] or "-"
            trans_count = len(data['transactions'])
            pemasukan, pengeluaran, saldo = calculate_stats(data['transactions'])
            
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])
            with col1:
                st.write(f"{nama}")
            with col2:
                st.write(f"NIM: {nim}")
            with col3:
                st.write(f"Jurusan: {jurusan}")
            with col4:
                st.write(f"Saldo: Rp {saldo:,.0f}")
            with col5:
                if st.button("📂", key=f"open_{nim}"):
                    st.session_state.current_student = nim
                    st.rerun()
            st.divider()
    else:
        st.info("👈 Mulai dengan menambahkan mahasiswa baru di sidebar!")

else:
    # Ada mahasiswa yang dipilih
    current_nim = st.session_state.current_student
    student_data = st.session_state.all_students[current_nim]
    biodata = student_data['biodata']
    transactions = student_data['transactions']
    
    # Header mahasiswa
    st.markdown(f"""
    <div class="student-card">
        <h1>👤 {biodata['nama'] or 'Nama Belum Diisi'}</h1>
        <p style="font-size: 18px;">NIM: {biodata['nim']} | {biodata['jurusan'] or 'Jurusan: -'} | Semester: {biodata['semester'] or '-'}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Dashboard Keuangan
    pemasukan_total, pengeluaran_total, saldo = calculate_stats(transactions)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💰 Total Pemasukan", f"Rp {pemasukan_total:,.0f}")
    with col2:
        st.metric("💸 Total Pengeluaran", f"Rp {pengeluaran_total:,.0f}")
    with col3:
        delta_color = "normal" if saldo >= 0 else "inverse"
        st.metric("💵 Saldo", f"Rp {saldo:,.0f}", delta_color=delta_color)
    with col4:
        st.metric("📝 Total Transaksi", len(transactions))
    
    st.divider()
    
    # Tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 Biodata", 
        "📈 Pemasukan", 
        "📉 Pengeluaran", 
        "📊 Analisis", 
        "📜 History",
        "📄 Laporan"
    ])
    
    # ===== TAB BIODATA =====
    with tab1:
        st.header("📋 Biodata Mahasiswa")
        
        with st.form("biodata_form"):
            st.subheader("Informasi Pribadi")
            col1, col2 = st.columns(2)
            
            with col1:
                nama = st.text_input("Nama Lengkap *", value=biodata['nama'])
                nim_display = st.text_input("NIM *", value=biodata['nim'], disabled=True)
                jurusan = st.text_input("Jurusan/Program Studi *", value=biodata['jurusan'])
                semester = st.text_input("Semester", value=biodata['semester'])
                angkatan = st.text_input("Angkatan", value=biodata['angkatan'])
            
            with col2:
                email = st.text_input("Email", value=biodata['email'])
                no_telp = st.text_input("No. Telepon/WhatsApp", value=biodata['no_telp'])
                alamat = st.text_area("Alamat Lengkap", value=biodata['alamat'], height=100)
            
            st.subheader("Informasi Orang Tua/Wali")
            col3, col4 = st.columns(2)
            
            with col3:
                nama_ortu = st.text_input("Nama Orang Tua/Wali", value=biodata['nama_ortu'])
            with col4:
                no_telp_ortu = st.text_input("No. Telepon Orang Tua/Wali", value=biodata['no_telp_ortu'])
            
            submit = st.form_submit_button("💾 Simpan Biodata", use_container_width=True)
            
            if submit:
                student_data['biodata'] = {
                    "nama": nama,
                    "nim": current_nim,
                    "jurusan": jurusan,
                    "semester": semester,
                    "angkatan": angkatan,
                    "email": email,
                    "no_telp": no_telp,
                    "alamat": alamat,
                    "nama_ortu": nama_ortu,
                    "no_telp_ortu": no_telp_ortu
                }
                save_all_data(st.session_state.all_students)
                st.success("✅ Biodata berhasil disimpan!")
                st.rerun()
    
    # ===== TAB PEMASUKAN =====
    with tab2:
        st.header("📈 Manajemen Pemasukan")
        
        with st.form("pemasukan_form", clear_on_submit=True):
            st.subheader("Tambah Pemasukan Baru")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                kategori_pemasukan = st.selectbox(
                    "Kategori *",
                    ["Beasiswa", "Uang Saku"]
                )
            
            with col2:
                jumlah_pemasukan = st.number_input("Jumlah (Rp) *", min_value=0, step=1000)
            
            with col3:
                tanggal_pemasukan = st.date_input("Tanggal *", value=datetime.now())
            
            keterangan_pemasukan = st.text_area("Keterangan Detail", placeholder="Opsional - Tambahkan catatan jika diperlukan")
            
            submit_pemasukan = st.form_submit_button("➕ Tambah Pemasukan", use_container_width=True)
            
            if submit_pemasukan:
                if kategori_pemasukan and jumlah_pemasukan > 0:
                    new_trans = {
                        "id": int(datetime.now().timestamp() * 1000),
                        "type": "pemasukan",
                        "kategori": kategori_pemasukan,
                        "jumlah": jumlah_pemasukan,
                        "tanggal": tanggal_pemasukan.strftime("%Y-%m-%d"),
                        "keterangan": keterangan_pemasukan,
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    student_data['transactions'].insert(0, new_trans)
                    save_all_data(st.session_state.all_students)
                    st.success(f"✅ Pemasukan Rp {jumlah_pemasukan:,.0f} berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("⚠ Mohon isi kategori dan jumlah!")
        
        st.divider()
        st.subheader("📝 Riwayat Pemasukan")
        
        pemasukan_list = [t for t in transactions if t['type'] == 'pemasukan']
        
        if pemasukan_list:
            # Summary kategori
            kategori_sum = get_category_summary(transactions, 'pemasukan')
            if kategori_sum:
                st.write("*Ringkasan per Kategori:*")
                cols = st.columns(len(kategori_sum))
                for idx, (cat, amount) in enumerate(kategori_sum.items()):
                    with cols[idx]:
                        st.metric(cat, f"Rp {amount:,.0f}")
            
            st.divider()
            
            for idx, t in enumerate(pemasukan_list):
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                    with col1:
                        st.write(f"{t['kategori']}")
                        st.caption(f"📅 {t['tanggal']}")
                    with col2:
                        if t['keterangan']:
                            st.caption(f"📝 {t['keterangan']}")
                    with col3:
                        st.markdown(f"<p class='big-metric' style='color: green;'>+ Rp {t['jumlah']:,.0f}</p>", unsafe_allow_html=True)
                    with col4:
                        if st.button("🗑", key=f"del_in_{t['id']}"):
                            student_data['transactions'] = [x for x in transactions if x['id'] != t['id']]
                            save_all_data(st.session_state.all_students)
                            st.rerun()
                    st.divider()
        else:
            st.info("📭 Belum ada pemasukan tercatat")
    
    # ===== TAB PENGELUARAN =====
    with tab3:
        st.header("📉 Manajemen Pengeluaran")
        
        with st.form("pengeluaran_form", clear_on_submit=True):
            st.subheader("Tambah Pengeluaran Baru")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                kategori_pengeluaran = st.selectbox(
                    "Kategori *",
                    ["Makan & Minum", "Transport", "Buku & Alat Tulis", "Kos/Sewa", 
                     "Internet & Pulsa", "Kesehatan", "Hiburan", "Lainnya"]
                )
                if kategori_pengeluaran == "Lainnya":
                    kategori_custom = st.text_input("Kategori Lainnya")
                    kategori_pengeluaran = kategori_custom if kategori_custom else "Lainnya"
            
            with col2:
                jumlah_pengeluaran = st.number_input("Jumlah (Rp) *", min_value=0, step=1000)
            
            with col3:
                tanggal_pengeluaran = st.date_input("Tanggal *", value=datetime.now())
            
            keterangan_pengeluaran = st.text_area("Keterangan Detail", placeholder="Opsional - Tambahkan catatan jika diperlukan")
            
            submit_pengeluaran = st.form_submit_button("➕ Tambah Pengeluaran", use_container_width=True)
            
            if submit_pengeluaran:
                if kategori_pengeluaran and jumlah_pengeluaran > 0:
                    new_trans = {
                        "id": int(datetime.now().timestamp() * 1000),
                        "type": "pengeluaran",
                        "kategori": kategori_pengeluaran,
                        "jumlah": jumlah_pengeluaran,
                        "tanggal": tanggal_pengeluaran.strftime("%Y-%m-%d"),
                        "keterangan": keterangan_pengeluaran,
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    student_data['transactions'].insert(0, new_trans)
                    save_all_data(st.session_state.all_students)
                    st.success(f"✅ Pengeluaran Rp {jumlah_pengeluaran:,.0f} berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("⚠ Mohon isi kategori dan jumlah!")
        
        st.divider()
        st.subheader("📝 Riwayat Pengeluaran")
        
        pengeluaran_list = [t for t in transactions if t['type'] == 'pengeluaran']
        
        if pengeluaran_list:
            # Summary kategori
            kategori_sum = get_category_summary(transactions, 'pengeluaran')
            if kategori_sum:
                st.write("*Ringkasan per Kategori:*")
                sorted_cats = sorted(kategori_sum.items(), key=lambda x: x[1], reverse=True)
                for cat, amount in sorted_cats[:5]:  # Top 5
                    percentage = (amount / pengeluaran_total * 100) if pengeluaran_total > 0 else 0
                    st.progress(percentage / 100, text=f"{cat}: Rp {amount:,.0f} ({percentage:.1f}%)")
            
            st.divider()
            
            for idx, t in enumerate(pengeluaran_list):
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                    with col1:
                        st.write(f"{t['kategori']}")
                        st.caption(f"📅 {t['tanggal']}")
                    with col2:
                        if t['keterangan']:
                            st.caption(f"📝 {t['keterangan']}")
                    with col3:
                        st.markdown(f"<p class='big-metric' style='color: red;'>- Rp {t['jumlah']:,.0f}</p>", unsafe_allow_html=True)
                    with col4:
                        if st.button("🗑", key=f"del_out_{t['id']}"):
                            student_data['transactions'] = [x for x in transactions if x['id'] != t['id']]
                            save_all_data(st.session_state.all_students)
                            st.rerun()
                    st.divider()
        else:
            st.info("📭 Belum ada pengeluaran tercatat")
    
    # ===== TAB ANALISIS =====
    with tab4:
        st.header("📊 Analisis Keuangan")
        
        if transactions:
            # Grafik Pie - Kategori Pengeluaran
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🥧 Distribusi Pengeluaran")
                kategori_pengeluaran = get_category_summary(transactions, 'pengeluaran')
                if kategori_pengeluaran:
                    fig_pie = px.pie(
                        values=list(kategori_pengeluaran.values()),
                        names=list(kategori_pengeluaran.keys()),
                        title="Pengeluaran per Kategori"
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                else:
                    st.info("Belum ada data pengeluaran")
            
            with col2:
                st.subheader("📊 Distribusi Pemasukan")
                kategori_pemasukan = get_category_summary(transactions, 'pemasukan')
                if kategori_pemasukan:
                    fig_pie2 = px.pie(
                        values=list(kategori_pemasukan.values()),
                        names=list(kategori_pemasukan.keys()),
                        title="Pemasukan per Kategori"
                    )
                    st.plotly_chart(fig_pie2, use_container_width=True)
                else:
                    st.info("Belum ada data pemasukan")
            
            # Grafik Tren Waktu
            st.subheader("📈 Tren Keuangan Bulanan")
            
            df = pd.DataFrame(transactions)
            df['tanggal'] = pd.to_datetime(df['tanggal'])
            df['bulan'] = df['tanggal'].dt.to_period('M').astype(str)
            
            pemasukan_bulanan = df[df['type'] == 'pemasukan'].groupby('bulan')['jumlah'].sum()
            pengeluaran_bulanan = df[df['type'] == 'pengeluaran'].groupby('bulan')['jumlah'].sum()
            
            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=pemasukan_bulanan.index,
                y=pemasukan_bulanan.values,
                mode='lines+markers',
                name='Pemasukan',
                line=dict(color='green', width=3)
            ))
            fig_line.add_trace(go.Scatter(
                x=pengeluaran_bulanan.index,
                y=pengeluaran_bulanan.values,
                mode='lines+markers',
                name='Pengeluaran',
                line=dict(color='red', width=3)
            ))
            fig_line.update_layout(
                title="Tren Pemasukan vs Pengeluaran",
                xaxis_title="Bulan",
                yaxis_title="Jumlah (Rp)"
            )
            st.plotly_chart(fig_line, use_container_width=True)
            
            # Rata-rata dan insights
            st.subheader("💡 Insights")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                avg_pemasukan = pemasukan_total / len([t for t in transactions if t['type'] == 'pemasukan']) if [t for t in transactions if t['type'] == 'pemasukan'] else 0
                st.metric("Rata-rata Pemasukan", f"Rp {avg_pemasukan:,.0f}")
            
            with col2:
                avg_pengeluaran = pengeluaran_total / len([t for t in transactions if t['type'] == 'pengeluaran']) if [t for t in transactions if t['type'] == 'pengeluaran'] else 0
                st.metric("Rata-rata Pengeluaran", f"Rp {avg_pengeluaran:,.0f}")
            
            with col3:
                saving_rate = ((pemasukan_total - pengeluaran_total) / pemasukan_total * 100) if pemasukan_total > 0 else 0
                st.metric("Tingkat Tabungan", f"{saving_rate:.1f}%")
            
        else:
            st.info("📊 Belum ada data untuk dianalisis. Mulai tambahkan transaksi!")
    
    # ===== TAB HISTORY =====
    with tab5:
        st.header("📜 History Semua Transaksi")
        
        if transactions:
            # Filter
            col1, col2, col3 = st.columns(3)
            with col1:
                filter_type = st.selectbox("Filter Tipe", ["Semua", "Pemasukan", "Pengeluaran"])
            with col2:
                date_from = st.date_input("Dari Tanggal", value=None)
            with col3:
                date_to = st.date_input("Sampai Tanggal", value=None)
            
            # Apply filter
            filtered_trans = transactions.copy()
            if filter_type == "Pemasukan":
                filtered_trans = [t for t in filtered_trans if t['type'] == 'pemasukan']
            elif filter_type == "Pengeluaran":
                filtered_trans = [t for t in filtered_trans if t['type'] == 'pengeluaran']
            
            if date_from:
                filtered_trans = [t for t in filtered_trans if datetime.strptime(t['tanggal'], '%Y-%m-%d').date() >= date_from]
            if date_to:
                filtered_trans = [t for t in filtered_trans if datetime.strptime(t['tanggal'], '%Y-%m-%d').date() <= date_to]
            
            st.write(f"*Menampilkan {len(filtered_trans)} transaksi*")
            st.divider()
            
            for t in filtered_trans:
                icon = "📈" if t['type'] == 'pemasukan' else "📉"
                color = "green" if t['type'] == 'pemasukan' else "red"
                sign = "+" if t['type'] == 'pemasukan' else "-"
                
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                with col1:
                    st.write(f"{icon} *{t['kategori']}*")
                    st.caption(f"📅 {t['tanggal']}")
                with col2:
                    if t['keterangan']:
                        st.caption(f"📝 {t['keterangan']}")
                with col3:
                    st.markdown(f"<p class='big-metric' style='color: {color};'>{sign} Rp {t['jumlah']:,.0f}</p>", unsafe_allow_html=True)
                with col4:
                    if st.button("🗑", key=f"del_hist_{t['id']}"):
                        student_data['transactions'] = [x for x in transactions if x['id'] != t['id']]
                        save_all_data(st.session_state.all_students)
                        st.rerun()
                st.divider()
            
            # Export to CSV
            if st.button("📥 Export ke CSV"):
                df_export = pd.DataFrame(filtered_trans)
                csv = df_export.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"transaksi_{current_nim}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("📭 Belum ada transaksi tercatat")
    
    # ===== TAB LAPORAN =====
    with tab6:
        st.header("📄 Laporan Keuangan")
        
        st.subheader(f"Laporan Keuangan - {biodata['nama']}")
        st.write(f"*NIM:* {biodata['nim']}")
        st.write(f"*Periode:* {datetime.now().strftime('%B %Y')}")
        
        st.divider()
        
        # Ringkasan