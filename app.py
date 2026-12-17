import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import sympy as sp

from model import (
    senaryo_analiz,
    egri_verisi_uret,
    _DIN,
    IZ_YARI,
    X_A,
    X_U,
)

st.set_page_config(page_title="Suspansiyon Kinematik Analiz", layout="wide")


def yay_ciz(ax, x1, y1, x2, y2, sarim=7, genislik=32, renk="#d97706"):
    """Amortisor ekseni uzerinde basikliga gore sikisan yay cizer."""
    dx, dy = x2 - x1, y2 - y1
    uzunluk = np.hypot(dx, dy)
    if uzunluk == 0:
        return
    ux, uy = dx / uzunluk, dy / uzunluk
    nx, ny = -uy, ux

    t_vals = np.linspace(0.28, 0.90, sarim * 2 + 1)
    xs, ys = [], []
    for i, t in enumerate(t_vals):
        px = x1 + t * dx
        py = y1 + t * dy
        if 0 < i < len(t_vals) - 1:
            yon = 1 if i % 2 == 1 else -1
            px += yon * genislik * nx
            py += yon * genislik * ny
        xs.append(px)
        ys.append(py)
    ax.plot(xs, ys, color=renk, linewidth=2.2, zorder=5)


def arac_gorseli_ciz(ax, basiklik, sonuc):
    """On gorunumden 2B arac silueti ve MacPherson geometrisini cizer."""
    h = basiklik

    # Zemin
    ax.fill_between([-1150, 1150], -180, 0, color="#e5e7eb", alpha=0.6, zorder=0)
    ax.axhline(0, color="#374151", linewidth=2, zorder=1)
    ax.axvline(0, color="#9ca3af", linestyle="-.", linewidth=1, zorder=1)

    # Sabit lastikler (sol ve sag)
    for isaret in (-1, 1):
        teker_x = isaret * IZ_YARI - 110
        ax.add_patch(
            Rectangle(
                (teker_x, 0),
                220,
                620,
                facecolor="#1f2937",
                edgecolor="#111827",
                linewidth=1.5,
                alpha=0.88,
                zorder=2,
            )
        )

    # Arac govdesi (basiklikla birlikte asagi-yukari hareket eder)
    alt_govde = [
        (-880, 215 - h),
        (-820, 185 - h),
        (820, 185 - h),
        (880, 215 - h),
        (890, 740 - h),
        (800, 830 - h),
        (-800, 830 - h),
        (-890, 740 - h),
    ]
    kabin = [
        (-740, 830 - h),
        (-560, 1330 - h),
        (560, 1330 - h),
        (740, 830 - h),
    ]
    on_cam = [
        (-665, 875 - h),
        (-515, 1275 - h),
        (515, 1275 - h),
        (665, 875 - h),
    ]

    ax.add_patch(
        Polygon(alt_govde, closed=True, facecolor="#64748b", edgecolor="#334155", linewidth=1.8, alpha=0.16, zorder=3)
    )
    ax.add_patch(
        Polygon(alt_govde, closed=True, facecolor="none", edgecolor="#334155", linewidth=1.8, zorder=3)
    )
    ax.add_patch(
        Polygon(kabin, closed=True, facecolor="#64748b", edgecolor="#334155", linewidth=1.8, alpha=0.14, zorder=3)
    )
    ax.add_patch(
        Polygon(kabin, closed=True, facecolor="none", edgecolor="#334155", linewidth=1.8, zorder=3)
    )
    ax.add_patch(
        Polygon(on_cam, closed=True, facecolor="#38bdf8", edgecolor="#0284c7", linewidth=1.0, alpha=0.18, zorder=3)
    )

    # Farlar, yan aynalar ve camurluk ust cizgisi
    for isaret in (-1, 1):
        far_x = 610 if isaret == 1 else -820
        ayna_x = 745 if isaret == 1 else -865
        ax.add_patch(
            Rectangle((far_x, 650 - h), 210, 70, facecolor="#fde047", edgecolor="#ca8a04", alpha=0.45, zorder=3)
        )
        ax.add_patch(
            Rectangle((ayna_x, 845 - h), 120, 62, facecolor="#475569", edgecolor="#334155", alpha=0.45, zorder=3)
        )
        # Camurluk boslugu cizgisi (stokta 690 mm -> lastik ustu 620 mm)
        ax.plot([isaret * 630, isaret * 870], [690 - h, 690 - h], color="#1e293b", linewidth=2.2, zorder=4)

    # Takoz vurma riski varsa yay kirmizi, normalde turuncu
    takoz_riski = sonuc["s_kalan"] <= 0 or sonuc["esnemeler_mm"] >= sonuc["s_kalan"]
    yay_renk = "#dc2626" if takoz_riski else "#d97706"

    # Sol ve sag MacPherson salincak, amortisor ve yaylar
    for isaret in (-1, 1):
        etiket_s = "Salincak" if isaret == 1 else None
        etiket_a = "Amortisor" if isaret == 1 else None
        ax.plot(
            [isaret * X_A, isaret * sonuc["x_B"]],
            [sonuc["y_A"], sonuc["y_B"]],
            color="#2563eb",
            marker="o",
            markersize=4,
            linewidth=3,
            label=etiket_s,
            zorder=4,
        )
        ax.plot(
            [isaret * sonuc["x_B"], isaret * X_U],
            [sonuc["y_B"], sonuc["y_U"]],
            color="#111827",
            marker="o",
            markersize=4,
            linewidth=2.8,
            label=etiket_a,
            zorder=4,
        )
        yay_ciz(ax, isaret * sonuc["x_B"], sonuc["y_B"], isaret * X_U, sonuc["y_U"], renk=yay_renk)

    # Sag tarafta geometrik kesisim uzantilari (IC ve RC)
    ax.plot([sonuc["x_B"], sonuc["x_IC"]], [sonuc["y_B"], sonuc["y_IC"]], "b:", alpha=0.45, zorder=3)
    ax.plot([X_U, sonuc["x_IC"]], [sonuc["y_U"], sonuc["y_IC"]], "g:", alpha=0.45, zorder=3)
    ax.plot([IZ_YARI, sonuc["x_IC"]], [0, sonuc["y_IC"]], "r--", alpha=0.65, label="RC Dogrusu", zorder=4)

    # Agirlik merkezi (CG), yalpa merkezi (RC) ve moment kolu
    ax.scatter([0], [sonuc["y_CG"]], color="#ea580c", s=85, zorder=6, label="Agirlik Merkezi (CG)")
    ax.scatter([0], [sonuc["y_RC"]], color="#dc2626", s=85, zorder=6, label="Yalpa Merkezi (RC)")
    ax.plot([0, 0], [sonuc["y_RC"], sonuc["y_CG"]], color="#dc2626", linewidth=2.6, zorder=5)

    # Tampon alti yerden yukseklik etiketi
    tampon_y = 185 - h
    ax.text(
        -520,
        max(tampon_y - 75, 22),
        f"Tampon alti: {tampon_y:.0f} mm",
        fontsize=8.5,
        color="#334155",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#cbd5e1", alpha=0.85),
        zorder=6,
    )

    ax.set_xlim(-1080, 1080)
    ax.set_ylim(-160, 1460)
    ax.set_aspect("equal")
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="upper right", fontsize=7.5, framealpha=0.85)


st.title("MacPherson On Suspansiyon: Basiklik ve Yalpa Analizi")
st.caption("Sembolik hesaplama (SymPy) tabanli 2B geometri ve ceyrek arac on analiz prototipi")

# Hazir senaryo yukleme
df_senaryo = pd.read_csv("senaryolar.csv")
gecerli_df = df_senaryo[df_senaryo["beklenen_durum"] != "Gecersiz"]

st.sidebar.header("Parametreler")
secim = st.sidebar.selectbox(
    "Hazir senaryo sec (veya asagidan degistir)",
    ["Ozel Ayar"] + gecerli_df["ad"].tolist(),
)

varsayilan = {"h": 0, "k": 25, "c": 1800, "m": 320}
if secim != "Ozel Ayar":
    satir = gecerli_df[gecerli_df["ad"] == secim].iloc[0]
    varsayilan = {
        "h": int(satir["basiklik_mm"]),
        "k": int(satir["k_yay_N_mm"]),
        "c": int(satir["c_amortisor_Ns_m"]),
        "m": int(satir["kutle_kg"]),
    }

basiklik = st.sidebar.slider("Alcaltma / Basiklik (mm)", -20, 70, varsayilan["h"], 1)
k_yay = st.sidebar.slider("Yay Sertligi k (N/mm)", 15, 90, varsayilan["k"], 1)
c_amort = st.sidebar.slider("Amortisor Sonumleme c (Ns/m)", 800, 6000, varsayilan["c"], 50)
kutle = st.sidebar.slider("Ceyrek Arac Kutlesi m (kg)", 220, 500, varsayilan["m"], 10)
hedef_zeta = st.sidebar.slider("Hedef Sonumleme Orani (zeta)", 0.25, 0.55, 0.35, 0.05)

sonuc = senaryo_analiz(basiklik, k_yay, c_amort, kutle, hedef_zeta)

# Ust metrikler
c1, c2, c3, c4 = st.columns(4)
c1.metric("Genel Durum", sonuc["durum"])
c2.metric("Yalpa Merkezi (RC)", f"{sonuc['y_RC']:.1f} mm")
c3.metric(
    "Moment Kolu (CG - RC)",
    f"{sonuc['moment_kolu']:.1f} mm",
    f"{sonuc['moment_artis_yuzde']:+.1f}% (stoga gore)",
    delta_color="inverse",
)
c4.metric("Sonumleme Orani (zeta)", f"{sonuc['zeta']:.2f}", f"fn: {sonuc['fn_hz']:.2f} Hz")

# Uyari ve notlar
if sonuc["durum"] == "Riskli":
    for n in sonuc["notlar"]:
        st.warning(n)
else:
    st.success(sonuc["notlar"][0])

# Grafikler
col_sol, col_sag = st.columns(2)

with col_sol:
    st.subheader("2B On Gorunum ve Canli Arac Durusu")
    fig1, ax1 = plt.subplots(figsize=(6.5, 5))
    arac_gorseli_ciz(ax1, basiklik, sonuc)
    st.pyplot(fig1)
    plt.close(fig1)

with col_sag:
    st.subheader("Basikliga Gore Yalpa Merkezi ve Moment Kolu")
    h_dizi, rc_dizi, L_dizi = egri_verisi_uret()
    fig2, ax2 = plt.subplots(figsize=(6.5, 5))

    ax2.plot(h_dizi, L_dizi, label="Moment Kolu L(h)", color="crimson", linewidth=2)
    ax2.plot(h_dizi, rc_dizi, label="Yalpa Merkezi y_RC(h)", color="steelblue", linewidth=2)
    ax2.axhline(0, color="black", linestyle=":", linewidth=1)
    ax2.axvline(basiklik, color="gray", linestyle="--", alpha=0.6)
    ax2.scatter([basiklik], [sonuc["moment_kolu"]], color="crimson", s=60, zorder=5)
    ax2.scatter([basiklik], [sonuc["y_RC"]], color="steelblue", s=60, zorder=5)

    ax2.set_xlabel("Alcaltma / Basiklik h (mm)")
    ax2.set_ylabel("Mesafe / Yukseklik (mm)")
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    st.pyplot(fig2)
    plt.close(fig2)

# Sembolik cozum ve oneri bolumu
st.divider()
sol_alt, sag_alt = st.columns(2)

with sol_alt:
    st.subheader("Sembolik Ters Cozum Onerileri")
    st.write(f"- Bu basiklikta ({basiklik} mm) araci 1 mm daha basmak moment kolunu **{sonuc['dL_dh']:.2f} mm** degistiriyor.")
    st.write(f"- Takoz vurmamasi icin onerilen minimum yay sertligi: **{sonuc['k_min_onerilen']:.1f} N/mm**")
    st.write(f"- Secili yay ({k_yay} N/mm) ve hedef zeta ({hedef_zeta}) icin onerilen amortisor: **{sonuc['c_onerilen']:.0f} Ns/m**")

with sag_alt:
    st.subheader("Kullanilan Sembolik Ifadeler")
    st.latex(r"c_{\text{opt}} = " + sp.latex(_DIN["c_opt_expr"]))
    st.latex(r"k_{\min} = " + sp.latex(_DIN["k_min_expr"]))
    st.latex(r"f_n = " + sp.latex(_DIN["fn_expr"]))

with st.expander("Pilot Test Veri Setini Goruntule (senaryolar.csv)"):
    st.dataframe(df_senaryo)

st.info(
    "Etik ve Guvenlik Uyarisi: Bu uygulama yalnizca egitim ve on analiz amaclidir. "
    "Gercek arac modifikasyonu, teknik muayene veya trafik guvenligi onayi yerine gecmez. "
    "Kullanicidan kisisel veri toplanmaz."
)

