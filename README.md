# YalpaSym - MacPherson Ön Süspansiyon Sembolik Analiz Aracı

Bu proje, Sembolik Hesaplama dersi kapsamında geliştirilmiş 2B MacPherson ön süspansiyon kinematik ve çeyrek araç ön analiz prototipidir. Araç alçaltma (basıklık) işlemlerinin yalpa merkezi (roll center), moment kolu ve yay-amortisör dengesi üzerindeki etkisini `SymPy` tabanlı deterministik denklemlerle analiz eder.

## Dosya Yapısı
- `model.py`: `SymPy` ile 2B doğru kesişimi, analitik türev (`dL/dh`) ve çeyrek araç ters çözüm (`c_opt`, `k_min`) fonksiyonları.
- `senaryolar.csv`: Stok, spor yay, presli yay, kesik yay, coilover ve sınır dışı durumları içeren 15 senaryoluk test veri seti.
- `test_et.py`: 15 senaryoda kural uyumu ile sembolik–sayısal türev sapmasını ölçen doğrulama betiği.
- `app.py`: Hareketli 2B araç duruşu, sıkışan yay görselleştirmesi ve basıklık–yalpa grafiği içeren Streamlit arayüzü.
- `requirements.txt`: Gerekli Python kütüphaneleri.

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python test_et.py
python -m streamlit run app.py
