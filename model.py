import sympy as sp
import numpy as np

# Referans C segmenti on suspansiyon olculeri (mm)
# x=0 arac orta ekseni, y=0 zemin
IZ_YARI = 750.0     # Tekerlek temas noktasi x_T
X_A = 330.0         # Salincak ic baglanti x
Y_A0 = 215.0        # Stok halde salincak ic baglanti y
Y_B = 200.0         # Alt rotil y (tekerlek gobegine bagli, sabit kabul)
X_B0 = 680.0        # Stok halde alt rotil x
X_U = 540.0         # Amortisor ust kule x
Y_U0 = 780.0        # Stok halde ust kule y
Y_CG0 = 520.0       # Stok halde agirlik merkezi yuksekligi
STOK_CALISMA = 85.0 # Stok sikisma payi (takoz mesafesi, mm)

L_KOL = float(np.hypot(X_B0 - X_A, Y_B - Y_A0))


def kinematik_sembolik_kur():
    """h (basiklik, mm; pozitif=alcaltma) degiskenine bagli sembolik ifadeleri dondurur."""
    h = sp.Symbol("h", real=True)

    y_A = Y_A0 - h
    y_U = Y_U0 - h
    y_CG = Y_CG0 - h

    # Salincak kolu sabit uzunlukta oldugu icin rotilin x konumu h'a bagli degisir
    x_B = X_A + sp.sqrt(L_KOL**2 - (Y_B - y_A)**2)

    # 1. Dogru: Salincak dogrusu (A -> B)
    m1 = (Y_B - y_A) / (x_B - X_A)

    # 2. Dogru: Amortisor eksenine (U -> B) dik ve U'dan gecen dogru
    m2 = -(x_B - X_U) / (Y_B - y_U)

    # Anlik Merkez (Instant Center): iki dogrunun kesisimi
    x_IC = (y_U - m2 * X_U - y_A + m1 * X_A) / (m1 - m2)
    y_IC = m1 * (x_IC - X_A) + y_A

    # Yalpa Merkezi (Roll Center): Tekerlek temas noktasi (IZ_YARI, 0) ile IC dogrusunun x=0 kesisimi
    y_RC = y_IC * IZ_YARI / (IZ_YARI - x_IC)

    # Moment kolu: Agirlik merkezi ile yalpa merkezi arasi dusey mesafe
    moment_kolu = y_CG - y_RC

    # Duyarlilik: Araci 1 mm daha basinca moment kolu kac mm uzuyor?
    dL_dh = sp.diff(moment_kolu, h)

    return {
        "h": h,
        "y_A": y_A,
        "y_U": y_U,
        "y_CG": y_CG,
        "x_B": x_B,
        "x_IC": x_IC,
        "y_IC": y_IC,
        "y_RC": y_RC,
        "moment_kolu": moment_kolu,
        "dL_dh": dL_dh,
        "m1": m1,
        "m2": m2,
    }


def dinamik_sembolik_kur():
    """Ceyrek arac yay/amortisor denklemlerinden optimum c ve minimum k ifadelerini cozer."""
    m, k_nm, c, zeta = sp.symbols("m k c zeta", positive=True)
    f_din, s_kalan = sp.symbols("F_din s_kalan", positive=True)

    # Sonumleme orani: zeta = c / (2 * sqrt(k * m))
    zeta_expr = c / (2 * sp.sqrt(k_nm * m))
    c_opt_expr = sp.solve(sp.Eq(zeta, zeta_expr), c)[0]

    # Dogal frekans (Hz)
    fn_expr = sp.sqrt(k_nm / m) / (2 * sp.pi)

    # Takoz vurmamasi icin gereken minimum yay sertligi (N/mm)
    k_nmm = sp.Symbol("k_nmm", positive=True)
    k_min_expr = sp.solve(sp.Eq(f_din / k_nmm, s_kalan), k_nmm)[0]

    return {
        "m": m,
        "k_nm": k_nm,
        "c": c,
        "zeta": zeta,
        "f_din": f_din,
        "s_kalan": s_kalan,
        "zeta_expr": zeta_expr,
        "c_opt_expr": c_opt_expr,
        "fn_expr": fn_expr,
        "k_min_expr": k_min_expr,
    }


# B Plani / hizlandirma: sembolik ifadeleri bir kez derleyip sayisal fonksiyona ceviriyoruz
_KIN = kinematik_sembolik_kur()
_DIN = dinamik_sembolik_kur()

_f_yRC = sp.lambdify(_KIN["h"], _KIN["y_RC"], "numpy")
_f_L = sp.lambdify(_KIN["h"], _KIN["moment_kolu"], "numpy")
_f_dL = sp.lambdify(_KIN["h"], _KIN["dL_dh"], "numpy")
_f_xB = sp.lambdify(_KIN["h"], _KIN["x_B"], "numpy")
_f_xIC = sp.lambdify(_KIN["h"], _KIN["x_IC"], "numpy")
_f_yIC = sp.lambdify(_KIN["h"], _KIN["y_IC"], "numpy")
_f_m1 = sp.lambdify(_KIN["h"], _KIN["m1"], "numpy")
_f_m2 = sp.lambdify(_KIN["h"], _KIN["m2"], "numpy")


def senaryo_analiz(basiklik_mm, k_yay_n_mm, c_amortisor, kutle_kg, hedef_zeta=0.35):
    """Tek bir arac konfigurasyonunu sinir kontroluyle birlikte analiz eder."""
    # Fiziksel ve geometrik sinir kontrolu
    if not (-50 <= basiklik_mm <= 80):
        return {"durum": "Gecersiz", "notlar": ["Basiklik -50 mm ile +80 mm arasinda olmali."]}
    if k_yay_n_mm <= 0 or c_amortisor <= 0 or kutle_kg <= 0:
        return {"durum": "Gecersiz", "notlar": ["Yay, amortisor ve kutle pozitif olmali."]}

    # Tekillik (paralel dogru) kontrolu
    m1_val = float(_f_m1(basiklik_mm))
    m2_val = float(_f_m2(basiklik_mm))
    if abs(m1_val - m2_val) < 1e-3:
        return {"durum": "Gecersiz", "notlar": ["Salincak ve amortisor dik dogrulari paralel, cozum tekil."]}

    y_rc = float(_f_yRC(basiklik_mm))
    y_cg = Y_CG0 - basiklik_mm
    moment_kolu = float(_f_L(basiklik_mm))
    stok_moment_kolu = float(_f_L(0.0))
    duyarlilik = float(_f_dL(basiklik_mm))
    moment_artis_yuzde = ((moment_kolu - stok_moment_kolu) / stok_moment_kolu) * 100.0

    # Ceyrek arac dinamigi (0.5g sehir ici tumsek yuklemesi varsayimi)
    k_nm = k_yay_n_mm * 1000.0
    f_dinamik = 0.5 * kutle_kg * 9.81
    s_kalan = STOK_CALISMA - basiklik_mm
    esnemeler_mm = f_dinamik / k_yay_n_mm

    zeta = float(_DIN["zeta_expr"].subs({
        _DIN["c"]: c_amortisor,
        _DIN["k_nm"]: k_nm,
        _DIN["m"]: kutle_kg,
    }))
    fn_hz = float(_DIN["fn_expr"].subs({
        _DIN["k_nm"]: k_nm,
        _DIN["m"]: kutle_kg,
    }))
    c_onerilen = float(_DIN["c_opt_expr"].subs({
        _DIN["zeta"]: hedef_zeta,
        _DIN["k_nm"]: k_nm,
        _DIN["m"]: kutle_kg,
    }))
    k_min_onerilen = float(_DIN["k_min_expr"].subs({
        _DIN["f_din"]: f_dinamik,
        _DIN["s_kalan"]: max(s_kalan, 1.0),
    }))

    notlar = []
    if s_kalan <= 0 or esnemeler_mm >= s_kalan:
        notlar.append(f"Takoz vurma riski: Kalan pay {s_kalan:.1f} mm, tumsek esnemesi {esnemeler_mm:.1f} mm.")
    if y_rc < 0:
        notlar.append(f"Yalpa merkezi yer altina indi ({y_rc:.1f} mm), virajda yatma artar.")
    if zeta < 0.22:
        notlar.append(f"Amortisor zayif (zeta={zeta:.2f}), arac tumsek sonrasi salinim yapar.")
    elif zeta > 0.70:
        notlar.append(f"Amortisor asiri sert (zeta={zeta:.2f}), konfor ciddi duser.")

    durum = "Riskli" if notlar else "Uygun"
    if not notlar:
        notlar.append("Geometri ve sonumleme temel guvenli aralikta.")

    return {
        "durum": durum,
        "notlar": notlar,
        "y_A": Y_A0 - basiklik_mm,
        "y_U": Y_U0 - basiklik_mm,
        "x_B": float(_f_xB(basiklik_mm)),
        "y_B": Y_B,
        "x_IC": float(_f_xIC(basiklik_mm)),
        "y_IC": float(_f_yIC(basiklik_mm)),
        "y_CG": y_cg,
        "y_RC": y_rc,
        "moment_kolu": moment_kolu,
        "moment_artis_yuzde": moment_artis_yuzde,
        "dL_dh": duyarlilik,
        "s_kalan": s_kalan,
        "esnemeler_mm": esnemeler_mm,
        "zeta": zeta,
        "fn_hz": fn_hz,
        "c_onerilen": c_onerilen,
        "k_min_onerilen": k_min_onerilen,
    }


def egri_verisi_uret(h_min=-20, h_max=70, adim=91):
    h_dizi = np.linspace(h_min, h_max, adim)
    return h_dizi, _f_yRC(h_dizi), _f_L(h_dizi)