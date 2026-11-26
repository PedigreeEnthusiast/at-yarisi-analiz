import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

class YenibeygirScraper:
    def __init__(self):
        self.base_url = "https://yenibeygir.com"
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})

    def bugunun_tarihi(self):
        return datetime.now().strftime("%d-%m-%Y")

    def isim_normalize(self, ad):
        temiz = re.sub(r"\b(G|K|D|SK|SKG|ÖG|GKR|DB|YP|TGK|DS|\*)\b", "", ad.upper())
        temiz = re.sub(r"[^A-ZÇĞİÖŞÜ0-9\s]", "", temiz)
        return " ".join(temiz.split())

    def aktif_hipodromlari_getir(self, hedef_tarih=None):
        tarih = hedef_tarih if hedef_tarih else self.bugunun_tarihi()
        sehirler = [
            ("İstanbul", "istanbul"), ("Bursa", "bursa"), ("İzmir", "izmir"),
            ("Antalya", "antalya"), ("Adana", "adana"), ("Ankara", "ankara"),
            ("Kocaeli", "kocaeli"), ("Şanlıurfa", "sanliurfa"), ("Diyarbakır", "diyarbakir"), ("Elazığ", "elazig")
        ]
        hipodromlar = {}
        try:
            r = self.session.get(f"{self.base_url}/{tarih}", timeout=12)
            html_low = r.text.lower()
            for ad, slug in sehirler:
                if f"/{tarih}/{slug}" in html_low or f"{slug} yarışları" in html_low:
                    hipodromlar[ad] = f"{self.base_url}/{tarih}/{slug}"
            # Eger ana sayfa yonlendirmesinde eksik kaldiysa Bursa/Istanbul/Izmir/Antalya kontrolu yap
            if len(hipodromlar) <= 1:
                for ad, slug in sehirler[:6]:
                    u = f"{self.base_url}/{tarih}/{slug}"
                    if ad not in hipodromlar:
                        chk = self.session.get(u, timeout=6)
                        if chk.status_code == 200 and f"{slug} at yarışı" in chk.text.lower():
                            hipodromlar[ad] = u
        except Exception as e:
            print(f"Bağlantı hatası: {e}")
        return tarih, hipodromlar

    def kosu_stilleri_cek(self, stil_url):
        stiller = {}
        if not stil_url:
            return stiller
        try:
            resp = self.session.get(stil_url, timeout=10)
            if resp.status_code != 200:
                return stiller
            soup = BeautifulSoup(resp.text, "lxml")
            sirali = []
            for a_tag in soup.find_all("a", href=re.compile(r"/at/\d+/")):
                at_adi = self.isim_normalize(a_tag.get_text(strip=True))
                if at_adi and at_adi not in sirali:
                    sirali.append(at_adi)
            n = len(sirali)
            for idx, ad in enumerate(sirali):
                if idx == 0:
                    stiller[ad] = "Kaçak (1. Lider)"
                elif idx < max(2, int(n * 0.35)):
                    stiller[ad] = "Ön Grup"
                elif idx < int(n * 0.70):
                    stiller[ad] = "Orta Grup"
                else:
                    stiller[ad] = "Bekleme / Sprinter"
        except Exception:
            pass
        return stiller

    def at_profil_derece_cek(self, at_href, mesafe, pist):
        if not at_href:
            return None
        full_u = at_href if at_href.startswith("http") else f"{self.base_url}{at_href}"
        try:
            resp = self.session.get(full_u, timeout=8)
            if resp.status_code != 200:
                return None
            soup = BeautifulSoup(resp.text, "lxml")
            en_iyi_sn = 9999.0
            en_iyi_str = None
            yakin_sn = 9999.0
            yakin_str = None
            en_az_fark = 9999
            for tr in soup.find_all("tr"):
                hucreler = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
                if len(hucreler) < 7:
                    continue
                for h in hucreler:
                    m_msf = re.search(r"\b(1\d{3}|2\d{3}|800|900)\b", h)
                    if m_msf and pist.lower()[:3] in h.lower():
                        b_msf = int(m_msf.group(1))
                        for dh in hucreler:
                            dm = re.fullmatch(r"(\d\.\d{2}\.\d{2}|\d{2}\.\d{2})", dh.strip())
                            if dm:
                                d_str = dm.group(1)
                                p = d_str.split(".")
                                sn = (int(p.pop(0))*60 + int(p.pop(0)) + int(p.pop(0))/100.0) if len(p)==3 else (int(p.pop(0)) + int(p.pop(0))/100.0)
                                if (b_msf/100.0)*5.5 <= sn <= (b_msf/100.0)*8.0:
                                    if b_msf == mesafe and sn < en_iyi_sn:
                                        en_iyi_sn = sn
                                        en_iyi_str = d_str
                                    elif b_msf != mesafe:
                                        fark = abs(b_msf - mesafe)
                                        if fark <= 400 and fark < en_az_fark:
                                            en_az_fark = fark
                                            yakin_sn = sn * (mesafe / b_msf)
                                            yakin_str = f"{d_str} ({b_msf}m)"
            if en_iyi_str:
                return (en_iyi_str, en_iyi_sn)
            if yakin_str:
                return (yakin_str, yakin_sn)
            return None
        except Exception:
            return None

    def bulten_cek(self, url, sehir="", detay_cek=True):
        resp = self.session.get(url, timeout=15)
        soup = BeautifulSoup(resp.text, "lxml")
        kosular = []

        # Sayfadaki gercek /stiller ve /pistmesafe linklerini sirasiyla topla
        stil_linkleri = []
        pm_linkleri = []
        for a in soup.find_all("a", href=True):
            h = a["href"]
            full_h = h if h.startswith("http") else f"{self.base_url}{h}"
            if h.endswith("/stiller") and full_h not in stil_linkleri:
                stil_linkleri.append(full_h)
            elif h.endswith("/pistmesafe") and full_h not in pm_linkleri:
                pm_linkleri.append(full_h)

        baslik_bloklari = []
        for tag in soup.find_all(["div", "h2", "h3"]):
            t = tag.get_text(" ", strip=True)
            if re.search(r"\d{4}\s*(Kum|Çim|Sentetik)", t, re.IGNORECASE) and ("Arap" in t or "İngiliz" in t) and len(t) < 250:
                if t not in baslik_bloklari:
                    baslik_bloklari.append(t)

        kosu_sayaci = 0
        for tablo in soup.find_all("table"):
            satirlar = tablo.find_all("tr")
            if len(satirlar) < 3:
                continue

            kosu_sayaci += 1
            ust_metin = baslik_bloklari.pop(0) if baslik_bloklari else ""
            mesafe_match = re.search(r"(\d{4})\s*(Kum|Çim|Sentetik)", ust_metin, re.IGNORECASE)
            mesafe = int(mesafe_match.group(1)) if mesafe_match else 1400
            pist = mesafe_match.group(2).capitalize() if mesafe_match else "Kum"
            irk = "Arap" if "Arap" in ust_metin else "İngiliz"

            s_url = stil_linkleri.pop(0) if stil_linkleri else ""
            p_url = pm_linkleri.pop(0) if pm_linkleri else ""

            stiller_map = self.kosu_stilleri_cek(s_url) if detay_cek else {}
            pistmsf_map = {}

            atlar = []
            for s_idx, tr in enumerate(satirlar):
                if s_idx == 0:
                    continue
                tds = tr.find_all("td")
                if len(tds) < 7:
                    continue
                tam_satir = " ".join(td.get_text(" ", strip=True) for td in tds)
                if "Koşmaz" in tam_satir:
                    continue

                at_link = tr.find("a", href=re.compile(r"/at/\d+/"))
                if not at_link:
                    continue

                at_ismi = self.isim_normalize(at_link.get_text(strip=True))
                no = str(len(atlar) + 1)
                baba, kisrak_babasi, kilo, jokey, jokey_uyum, son_yarislar = "Bilinmiyor", "Bilinmiyor", "58", "", "", ""

                for c_idx, td in enumerate(tds):
                    txt = td.get_text(" ", strip=True)
                    if c_idx == 0:
                        agf_rakam = re.sub(r"\D", "", txt)
                        if agf_rakam:
                            agf = f"%{agf_rakam}"
                    elif c_idx == 1:
                        rakam = re.sub(r"\D", "", txt)
                        if rakam: no = rakam
                    elif c_idx == 2:
                        suplar = [sp.get_text(strip=True) for sp in td.find_all("sup") if sp.get_text(strip=True)]
                        if suplar:
                            taki_str = " ".join(suplar)
                            taki = f"{taki_str} (DEĞİŞİKLİK!)" if "*" in suplar else taki_str
                        # Hucredeki "|" veya satir ayiricilarla Baba - Kisrak Babasini yakala
                        parca_txt = td.get_text(" | ", strip=True)
                        if " - " in parca_txt:
                            bolumler = parca_txt.split(" - ")
                            sol_kelimeler = [w.strip() for w in bolumler.pop(0).split("|") if w.strip()]
                            sag_kelimeler = [w.strip() for w in bolumler.pop(0).split("|") if w.strip()]
                            if sol_kelimeler:
                                baba = self.isim_normalize(sol_kelimeler.pop())
                            if sag_kelimeler:
                                kisrak_babasi = self.isim_normalize(sag_kelimeler.pop(0))
                    elif c_idx == 3:
                        t_low = txt.lower().strip()
                        if re.match(r"\d+ya", t_low) or "dhö" in ust_metin.lower() or "arap" in ust_metin.lower():
                            irk = "Arap"
                        elif re.match(r"\d+y[dka]", t_low) or "ingiliz" in ust_metin.lower():
                            irk = "İngiliz"
                    elif c_idx == 4:
                        parca = txt.split()
                        if parca: kilo = parca.pop(0)
                    elif c_idx == 5:
                        uyum_m = re.search(r"(\d+/\d+)", txt)
                        jokey_uyum = uyum_m.group(1) if uyum_m else ""
                        jokey = re.sub(r"\d+/\d+|AP", "", txt).strip()
                    elif c_idx in (8, 9) and len(txt) >= 5:
                        son_yarislar = txt

                stil = stiller_map.get(at_ismi, "Bilgi Yok")
                d_bilgi = self.at_profil_derece_cek(at_link.get("href",""), mesafe, pist) if detay_cek else None
                derece_str, derece_sn = d_bilgi if d_bilgi else ("Bilgi Yok", None)

                atlar.append({
                    "no": no, "isim": at_ismi, "baba": baba, "kisrak_babasi": kisrak_babasi,
                    "kilo": kilo, "jokey": jokey, "jokey_uyum": jokey_uyum,
                    "son_yarislar": son_yarislar, "agf": agf, "taki": taki, "stil": stil, "derece": derece_str, "derece_sn": derece_sn
                })

            if atlar:
                kosular.append({"kosu_no": kosu_sayaci, "baslik": f"{kosu_sayaci}. Koşu", "mesafe": mesafe, "pist": pist, "irk": irk, "atlar": atlar})

        return kosular
