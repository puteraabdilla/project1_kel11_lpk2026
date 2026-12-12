import re
import streamlit as st

# Database Massa Atom Relatif (Ar) standar IUPAC
AR_UNSUR = {
    "H": 1.008,
    "He": 4.0026,
    "Li": 6.94,
    "Be": 9.0122,
    "B": 10.81,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "F": 18.998,
    "Ne": 20.180,
    "Na": 22.990,
    "Mg": 24.305,
    "Al": 26.982,
    "Si": 28.085,
    "P": 30.974,
    "S": 32.06,
    "Cl": 35.45,
    "Ar": 39.948,
    "K": 39.098,
    "Ca": 40.078,
    "Sc": 44.956,
    "Ti": 47.867,
    "V": 50.942,
    "Cr": 51.996,
    "Mn": 54.938,
    "Fe": 55.845,
    "Co": 58.933,
    "Ni": 58.693,
    "Cu": 63.546,
    "Zn": 65.38,
    "Ga": 69.723,
    "Ge": 72.630,
    "As": 74.922,
    "Se": 78.971,
    "Br": 79.904,
    "Kr": 83.798,
    "Rb": 85.468,
    "Sr": 87.62,
    "Y": 88.906,
    "Zr": 91.224,
    "Nb": 92.906,
    "Mo": 95.95,
    "Ag": 107.87,
    "Cd": 112.41,
    "In": 114.82,
    "Sn": 118.71,
    "Sb": 121.76,
    "Te": 127.60,
    "I": 126.90,
    "Xe": 131.29,
    "Cs": 132.91,
    "Ba": 137.33,
    "Pt": 195.08,
    "Au": 196.97,
    "Hg": 200.59,
    "Pb": 207.2,
    "Bi": 208.98,
}


def hitung_mr_bagian(rumus: str) -> float:
    """Menghitung Mr dari satu bagian rumus kimia (mendukung tanda kurung)."""
    # Ubah kurung siku/kurawal menjadi kurung biasa
    rumus = rumus.replace("[", "(").replace("]", ")")

    # Ekspansi tanda kurung dari dalam ke luar, misal Ca(OH)2 -> CaO2H2
    while "(" in rumus:
        match = re.search(r"\(([^()]+)\)(\d*)", rumus)
        if not match:
            raise ValueError("Format tanda kurung tidak valid.")
        isi, pengali = match.groups()
        pengali = int(pengali) if pengali else 1

        # Kalikan setiap atom di dalam kurung
        ekspansi = ""
        for atom, jumlah in re.findall(r"([A-Z][a-z]*)(\d*)", isi):
            jml_baru = (int(jumlah) if jumlah else 1) * pengali
            ekspansi += f"{atom}{jml_baru}"

        rumus = rumus[: match.start()] + ekspansi + rumus[match.end() :]

    # Hitung total massa atom
    tokens = re.findall(r"([A-Z][a-z]*)(\d*)", rumus)
    if "".join(a + j for a, j in tokens) != rumus:
        raise ValueError(f"Terdapat karakter atau simbol unsur tidak dikenal pada: {rumus}")

    total_mr = 0.0
    for atom, jumlah in tokens:
        if atom not in AR_UNSUR:
            raise ValueError(f"Unsur '{atom}' belum terdaftar di database Ar.")
        jml = int(jumlah) if jumlah else 1
        total_mr += AR_UNSUR[atom] * jml

    return total_mr


def hitung_mr_lengkap(rumus_input: str) -> float:
    """Mendukung senyawa hidrat yang dipisahkan tanda titik (.), misal CuSO4.5H2O."""
    rumus_bersih = rumus_input.strip().replace("·", ".")
    if not rumus_bersih:
        return 0.0

    bagian_list = rumus_bersih.split(".")
    mr_total = 0.0

    for bagian in bagian_list:
        match = re.match(r"^(\d+)(.*)$", bagian)
        if match:
            koefisien = int(match.group(1))
            senyawa = match.group(2)
        else:
            koefisien = 1
            senyawa = bagian
        mr_total += koefisien * hitung_mr_bagian(senyawa)

    return mr_total


# --- KONFIGURASI HALAMAN STREAMLIT ---
st.set_page_config(page_title="Kalkulator Preparasi Larutan", page_icon="🧪", layout="centered")

st.title("🧪 Kalkulator Mr & Preparasi Larutan")
st.markdown("Hitung massa molekul relatif ($M_r$), bobot penimbangan zat padat, serta volume pemipetan larutan stok.")

# --- BAGIAN 1: HITUNG MR SENYAWA ---
st.subheader("1. Penentuan Massa Molekul Relatif ($M_r$)")
rumus_kimia = st.text_input(
    "Masukkan Rumus Kimia Senyawa",
    value="CuSO4.5H2O",
    help="Contoh: NaOH, H2SO4, Ca(OH)2, K2Cr2O7, CuSO4.5H2O (gunakan huruf kapital yang benar).",
)

mr_terhitung = 0.0
if rumus_kimia:
    try:
        mr_terhitung = hitung_mr_lengkap(rumus_kimia)
        st.success(f"**$M_r$ {rumus_kimia}** = **{mr_terhitung:.3f} g/mol**")
    except ValueError as e:
        st.error(f"Kesalahan input rumus: {e}")

st.divider()

# --- BAGIAN 2: PERHITUNGAN BOBOT / VOLUME ---
st.subheader("2. Perhitungan Bobot Timbang & Volume Larutan")

tab_padat, tab_cair = st.tabs(["⚖️ Dari Zat Padat (Bobot Timbang)", "💧 Dari Larutan Pekat / Stok (Volume)"])

# TAB 1: ZAT PADAT -> BOBOT (GRAM)
with tab_padat:
    col1, col2 = st.columns(2)
    with col1:
        jenis_kons_padat = st.selectbox("Satuan Konsentrasi Target", ["Molaritas (M)", "Normalitas (N)"], key="kons_padat")
        nilai_kons_padat = st.number_input("Nilai Konsentrasi Target", min_value=0.0001, value=0.1000, format="%.4f", key="val_padat")
    with col2:
        volume_target_ml = st.number_input("Volume Larutan yang Dibuat (mL)", min_value=0.1, value=100.0, step=10.0, key="vol_padat")
        kemurnian_padat = st.number_input("Kemurnian / Assay (%)", min_value=1.0, max_value=100.0, value=100.0, step=0.5, key="kemurnian_padat")

    valensi_padat = 1
    if jenis_kons_padat == "Normalitas (N)":
        valensi_padat = st.number_input("Faktor Ekivalen / Valensi ($n$)", min_value=1, value=1, step=1, key="valensi_padat")

    if mr_terhitung > 0:
        # Rumus: gram = (M * V(L) * Mr) / (kemurnian / 100)
        molaritas_ekuivalen = nilai_kons_padat / valensi_padat
        bobot_gram = (molaritas_ekuivalen * (volume_target_ml / 1000.0) * mr_terhitung) / (kemurnian_padat / 100.0)
        bobot_mg = bobot_gram * 1000.0

        st.info(
            f"**Hasil Perhitungan Penimbangan:**\n"
            f"- Bobot yang harus ditimbang: **{bobot_gram:.4f} gram** ({bobot_mg:.2f} mg)\n"
            f"- Larutkan dalam pelarut hingga volume tepat **{volume_target_ml} mL**."
        )

# TAB 2: LARUTAN PEKAT -> VOLUME YANG DIPIPET (mL)
with tab_cair:
    mode_cair = st.radio(
        "Sumber Larutan Stok:",
        ["Larutan Pekat (% b/b & Massa Jenis)", "Pengenceran Larutan Stok (M1 · V1 = M2 · V2)"],
        horizontal=True,
    )

    if mode_cair == "Larutan Pekat (% b/b & Massa Jenis)":
        col1, col2 = st.columns(2)
        with col1:
            kadar_persen = st.number_input("Kadar Larutan Pekat (% b/b)", min_value=0.1, max_value=100.0, value=37.0, step=0.5)
            densitas = st.number_input("Massa Jenis / Densitas (g/mL)", min_value=0.1, value=1.19, step=0.01, format="%.3f")
            jenis_kons_cair = st.selectbox("Satuan Konsentrasi Target", ["Molaritas (M)", "Normalitas (N)"], key="kons_cair")
        with col2:
            target_kons_cair = st.number_input("Konsentrasi Target", min_value=0.0001, value=0.1000, format="%.4f", key="val_cair")
            target_vol_cair = st.number_input("Volume Larutan Target (mL)", min_value=0.1, value=100.0, step=10.0, key="vol_cair")
            valensi_cair = 1
            if jenis_kons_cair == "Normalitas (N)":
                valensi_cair = st.number_input("Faktor Ekivalen / Valensi ($n$)", min_value=1, value=1, step=1, key="valensi_cair")

        if mr_terhitung > 0:
            # M_pekat = (% * densitas * 10) / Mr
            m_pekat = (kadar_persen * densitas * 10.0) / mr_terhitung
            n_pekat = m_pekat * valensi_cair
            kons_stok = n_pekat if jenis_kons_cair == "Normalitas (N)" else m_pekat

            # V1 = (C2 * V2) / C1
            vol_pipet_ml = (target_kons_cair * target_vol_cair) / kons_stok

            st.info(
                f"**Hasil Perhitungan Pemipetan:**\n"
                f"- Konsentrasi larutan pekat awal: **{kons_stok:.2f} {jenis_kons_cair[-2]}**\n"
                f"- Volume larutan pekat yang harus dipipet: **{vol_pipet_ml:.3f} mL**\n"
                f"- Encerkan dengan akuades dalam labu ukur hingga **{target_vol_cair} mL**."
            )

    else:
        col1, col2 = st.columns(2)
        with col1:
            c1 = st.number_input("Konsentrasi Stok Awal ($C_1$)", min_value=0.0001, value=1.0000, format="%.4f")
            c2 = st.number_input("Konsentrasi Target ($C_2$)", min_value=0.0001, value=0.0500, format="%.4f")
        with col2:
            v2 = st.number_input("Volume Akhir Target ($V_2$ dalam mL)", min_value=0.1, value=100.0, step=10.0)

        if c2 > c1:
            st.warning("Konsentrasi target ($C_2$) tidak boleh lebih besar dari konsentrasi stok ($C_1$).")
        else:
            v1 = (c2 * v2) / c1
            st.info(
                f"**Hasil Pengenceran:**\n"
                f"- Pipet larutan stok sebanyak **{v1:.3f} mL**\n"
                f"- Tambahkan pelarut hingga volume akhir **{v2} mL**."
            )
