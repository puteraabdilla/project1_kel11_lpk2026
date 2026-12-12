import streamlit as st

st.set_page_config(page_title="Kalkulator Streamlit", page_icon="🧮", layout="centered")

st.title("🧮 Kalkulator Python Streamlit")
st.caption("Masukkan dua angka dan pilih operasi matematika.")

col1, col2 = st.columns(2)
with col1:
    angka1 = st.number_input("Angka Pertama", value=0.0, step=1.0, format="%.4f")
with col2:
    angka2 = st.number_input("Angka Kedua", value=0.0, step=1.0, format="%.4f")

operasi = st.selectbox(
    "Pilih Operasi",
    (
        "Tambah (+)",
        "Kurang (-)",
        "Kali (×)",
        "Bagi (÷)",
        "Pangkat (^)",
    ),
)

if st.button("Hitung", type="primary", use_container_width=True):
    if operasi == "Tambah (+)":
        hasil = angka1 + angka2
        st.success(f"Hasil: **{hasil:g}**")
    elif operasi == "Kurang (-)":
        hasil = angka1 - angka2
        st.success(f"Hasil: **{hasil:g}**")
    elif operasi == "Kali (×)":
        hasil = angka1 * angka2
        st.success(f"Hasil: **{hasil:g}**")
    elif operasi == "Bagi (÷)":
        if angka2 == 0:
            st.error("Error: Pembagian dengan nol tidak diperbolehkan.")
        else:
            hasil = angka1 / angka2
            st.success(f"Hasil: **{hasil:g}**")
    elif operasi == "Pangkat (^)":
        hasil = angka1 ** angka2
        st.success(f"Hasil: **{hasil:g}**")
