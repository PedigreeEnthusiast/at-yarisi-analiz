import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from scraper import YenibeygirScraper
from analyzer import YarisAnalizMotoru

st.set_page_config(page_title="At Yarışı Analiz Sistemi", layout="wide")
st.title("🏇 Canlı At Yarışı Gidişat, Pedigri & Tempo Analizi")

scraper = YenibeygirScraper()
motor = YarisAnalizMotoru()

col1, col2 = st.columns(2)
bugun = datetime.now().strftime("%d-%m-%Y")
yarin = (datetime.now() + timedelta(days=1)).strftime("%d-%m-%Y")

with col1:
    tarih_secim = st.selectbox("Tarih Seçin", [bugun, yarin])
with col2:
    tarih, hipodromlar = scraper.aktif_hipodromlari_getir(tarih_secim)
    sehir = st.selectbox("Hipodrom Seçin", list(hipodromlar.keys()) if hipodromlar else ["Bülten Yok"])

if st.button("Analizi Başlat", type="primary") and hipodromlar and sehir in hipodromlar:
    with st.spinner(f"{sehir} bülteni ve canlı veriler çekiliyor..."):
        kosular = scraper.bulten_cek(hipodromlar[sehir], sehir=sehir, detay_cek=True)
        for k in kosular:
            tempo = motor.yaris_temposu_belirle(k["atlar"])
            tahmini, hedef_sn = motor.tahmini_bitiris_derecesi(k["irk"], k["pist"], k["mesafe"], k["atlar"])
            st.subheader(f"{sehir.upper()} - {k['kosu_no']}. Koşu | {k['irk']} | {k['mesafe']}m {k['pist']}")
            st.info(f"**Tempo:** {tempo}  |  **Tahmini Bitiriş:** {tahmini}")
            satirlar = []
            for at in k["atlar"]:
                an = motor.at_puanla(at, k, tempo, hedef_sn)
                satirlar.append({
                    "No": at["no"], "At İsmi": at["isim"], "Orijin": f"{at['baba']} - {at['kisrak_babasi']}",
                    "AGF": at.get("agf", "-"), "Kilo": at["kilo"], "Takı": at.get("taki", "-"),
                    "Jokey": at["jokey"], "Yarış Stili": an["stil"], "Pedigri": an["pedigri_etiket"],
                    "Derece": an["derece"], "Son Yarışlar": at["son_yarislar"], "Puan": an["kazanma_puani"]
                })
            df = pd.DataFrame(satirlar).sort_values(by="Puan", ascending=False)
            st.dataframe(df, use_container_width=True, hide_index=True)
