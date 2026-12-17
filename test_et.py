import time
import pandas as pd
from model import senaryo_analiz, _f_L

df = pd.read_csv("senaryolar.csv")

dogru = 0
max_turev_hata = 0.0
basla = time.perf_counter()

print(f"{'ID':<4} {'Senaryo':<36} {'Beklenen':<10} {'Tahmin':<10} {'RC(mm)':<8} {'Zeta':<6}")
print("-" * 80)

for _, row in df.iterrows():
    h = float(row["basiklik_mm"])
    sonuc = senaryo_analiz(
        basiklik_mm=h,
        k_yay_n_mm=float(row["k_yay_N_mm"]),
        c_amortisor=float(row["c_amortisor_Ns_m"]),
        kutle_kg=float(row["kutle_kg"]),
    )

    beklenen = str(row["beklenen_durum"]).strip()
    tahmin = sonuc["durum"]
    if tahmin == beklenen:
        dogru += 1

    # Gecerli senaryolarda sembolik turev vs sayisal merkezi fark kontrolu
    if tahmin != "Gecersiz":
        eps = 1e-3
        sayisal_turev = (float(_f_L(h + eps)) - float(_f_L(h - eps))) / (2 * eps)
        hata = abs(sonuc["dL_dh"] - sayisal_turev)
        max_turev_hata = max(max_turev_hata, hata)
        rc_str = f"{sonuc['y_RC']:.1f}"
        zeta_str = f"{sonuc['zeta']:.2f}"
    else:
        rc_str = "-"
        zeta_str = "-"

    print(f"{row['senaryo_id']:<4} {row['ad']:<36} {beklenen:<10} {tahmin:<10} {rc_str:<8} {zeta_str:<6}")

sure_ms = (time.perf_counter() - basla) * 1000
print("-" * 80)
print(f"Senaryo uyumu       : {dogru}/{len(df)} (%{100 * dogru / len(df):.1f})")
print(f"Maks. turev sapmasi : {max_turev_hata:.2e}")
print(f"Toplam test suresi  : {sure_ms:.2f} ms")