import json, os, re, time, cloudscraper
from bs4 import BeautifulSoup

class YarisAnalizMotoru:
    def __init__(self):
        self.arap_orijin = json.load(open("arap_orijin.json", encoding="utf-8")) if os.path.exists("arap_orijin.json") else {}
        self.cache_file = "pedigree_cache.json"
        self.pedigree_cache = json.load(open(self.cache_file, encoding="utf-8")) if os.path.exists(self.cache_file) else {}
        self.pq = cloudscraper.create_scraper(browser={"browser": "chrome", "platform": "darwin", "mobile": False})
        self.ingiliz_aygir = {
            "LION HEART": (2.33, 0.65), "SUPER SAVER": (1.67, 0.40), "TIZWAY": (1.45, 0.25),
            "VICTORY GALLOP": (1.15, 0.10), "TORUK MACTO": (2.10, 0.55), "LUXOR": (1.80, 0.45),
            "APPROVE": (2.60, 0.75), "GOOD CURRY": (2.40, 0.70), "DISTANT SHINING": (2.20, 0.60),
            "FLY BY ME": (1.25, 0.15), "BLUEGRASS CAT": (1.90, 0.50), "MYBOYCHARLIE": (2.50, 0.72),
            "KLUGER": (1.10, 0.05), "TIGER MOTH": (0.85, -0.15), "ENYALIOS": (1.35, 0.20),
            "CATAPULT": (2.75, 0.80), "EUPRHATES": (1.30, 0.18), "EUPHRATES": (1.30, 0.18),
            "TOUCH THE WOLF": (1.75, 0.42), "AVERY ISLAND": (2.05, 0.52), "ABJAR ACADEMY": (1.95, 0.48),
            "BATTLEGROUND": (1.40, 0.22), "EPAULETTE": (2.45, 0.68), "SEA SOUND": (1.50, 0.28),
            "MENDIP": (1.38, 0.24), "NATIVE KHAN": (1.55, 0.30), "KANEKO": (1.70, 0.38),
            "DAREDEVIL": (1.85, 0.44), "SMART ROBIN": (1.12, 0.08), "SCARFACE": (1.65, 0.36),
            "TOROK": (2.15, 0.58), "PACO BOY": (2.55, 0.74), "BUSHRANGER": (2.80, 0.82),
            "POWERSCOURT": (1.05, 0.02), "AUTHORIZED": (0.78, -0.22), "DR FONG": (1.42, 0.24),
            "EL CORREDOR": (2.65, 0.76), "CUVEE": (2.90, 0.85), "THREE VALLEYS": (2.18, 0.56),
            "MENDELSSOHN": (1.72, 0.41), "BODEMEISTER": (1.88, 0.46), "KLIMT": (2.48, 0.70),
            "GRAYDAR": (2.12, 0.54), "TRAPPE SHOT": (2.62, 0.75), "ZOFFANY": (1.92, 0.49),
            "KING DAVID": (1.48, 0.26), "JUSTENUFFHUMOR": (1.52, 0.29), "ABBAS YOLCU": (1.32, 0.19),
            "ÇAKAL CARLOS": (2.25, 0.62),             "GRAYSTORM": (1.18, 0.12), "PAPA CLEM": (1.42, 0.24), "KULOĞLU": (1.58, 0.32),
            "JUNGLE MAN": (1.96, 0.49), "AKINŞAH": (1.72, 0.40), "DEHA": (1.45, 0.25),
            "YAVUZSTAR": (1.64, 0.35), "CURTAIN CALL": (1.08, 0.04), "VELOCIRAPTOR": (2.05, 0.52),
            "INVINCIBLE SON": (2.30, 0.64), "MENDIP": (1.38, 0.24), "BATTLEGROUND": (1.40, 0.22), "VICTOIRE PISA": (1.18, 0.12),
            "COPPERFIELD": (2.05, 0.52), "TRIPLE BONUS": (1.95, 0.48), "RUN AWAY AND HIDE": (2.35, 0.65),
            "KINOWA": (1.60, 0.34), "WAR CORRESPONDENT": (1.45, 0.25), "MİTİCO": (2.15, 0.56),
            "VOODOO SONG": (2.28, 0.62), "TOCCET": (1.82, 0.44), "FEARLESS KING": (1.76, 0.40),
            "HAKEEM": (1.68, 0.38), "SHARP AZTECA": (2.70, 0.78), "SADLERS JOY": (0.82, -0.18),
            "UNACCOUNTED FOR": (1.44, 0.25), "MOUNTAIN CAT": (2.38, 0.66), "DIVINE LIGHT": (1.62, 0.35),
            "SRI PEKAN": (2.14, 0.55), "EAGLE EYED": (2.22, 0.60), "BIN AJWAAD": (1.35, 0.20),
            "RED GIANT": (1.78, 0.42), "BANKNOTE": (1.90, 0.48), "BOSPORUS": (1.50, 0.28),
            "CAPTAIN RIO": (2.55, 0.74), "ROYAL ABJAR": (2.05, 0.52), "YONAGUSKA": (2.35, 0.65),
            "PLEASANTLY PERFECT": (1.10, 0.06), "STRIKE THE GOLD": (1.28, 0.16), "MARJU": (1.36, 0.22), "ALWAYS MARJU": (1.36, 0.22),
            "ALWAYS A CLASSIC": (1.22, 0.14), "SHAMARDAL": (2.15, 0.56), "GALILEO": (0.88, -0.12),
            "DUBAWI": (1.95, 0.48), "FRANKEL": (1.42, 0.24),             "SEA THE STARS": (1.08, 0.04), "AFTER MARKET": (1.62, 0.35), "WIN RIVER WIN": (1.88, 0.46),
            "MARCAVELLY": (2.32, 0.64), "DAI JIN": (0.86, -0.14), "SIDNEYS CANDY": (2.28, 0.62),
            "EXPANSION": (1.18, 0.12), "CRACKERJACK KING": (0.94, -0.06), "LILBOURNE LAD": (2.58, 0.74),
            "FAST COMPANY": (2.16, 0.56), "DUTCH ART": (2.44, 0.68), "FOOTSTEPSINTHESAND": (2.08, 0.52),
            "EXCEED AND EXCEL": (2.68, 0.78), "TAMAYUZ": (1.74, 0.40), "TEOFILO": (1.14, 0.08),
            "NEW APPROACH": (1.12, 0.06), "CAMELOT": (0.84, -0.16), "AUSTRALIA": (0.96, -0.04),
            "KINGMAN": (1.86, 0.45), "LOPE DE VEGA": (1.78, 0.42), "SIYOUNI": (2.02, 0.50),
            "WOOTTON BASSETT": (1.84, 0.44), "DARK ANGEL": (2.64, 0.76), "KODIAC": (2.72, 0.79),
            "ACCLAMATION": (2.78, 0.81), "MEHMAS": (2.74, 0.80), "NIGHT OF THUNDER": (1.94, 0.48),
            "BLUE POINT": (2.66, 0.77), "CHURCHILL": (1.54, 0.30), "GLENEAGLES": (1.64, 0.36),
            "SAXON WARRIOR": (1.16, 0.10), "STARSPANGLEDBANNER": (2.52, 0.72), "EL NINO": (2.12, 0.54),
            "COOPERATIVE": (1.46, 0.25), "SMARTY JONES": (2.24, 0.60), "TAPIT": (1.56, 0.31),
            "CURLIN": (1.34, 0.20), "INTO MISCHIEF": (2.46, 0.69), "UNCLE MO": (1.96, 0.49),
            "QUALITY ROAD": (1.82, 0.43), "GHOSTZAPPER": (1.76, 0.41), "SPEIGHTSTOWN": (2.60, 0.75),
            "MORE THAN READY": (2.26, 0.61), "KITTEN JOY": (0.92, -0.08), "WAR FRONT": (2.34, 0.65),
            "MEDAGLIA DORO": (1.32, 0.19), "CANDY RIDE": (1.70, 0.38), "STREET SENSE": (1.42, 0.24),
            "HARD SPUN": (1.68, 0.37), "BERNARDINI": (1.24, 0.14), "MALIBU MOON": (1.72, 0.39),
            "EMPIRE MAKER": (1.06, 0.03), "DISTORTED HUMOR": (2.20, 0.58), "GIANT CAUSEWAY": (1.38, 0.22),
            "STORM CAT": (2.54, 0.73), "A P INDY": (1.10, 0.05), "SADLERS WELLS": (0.80, -0.20),
            "DANEHILL": (2.10, 0.55), "MR PROSPECTOR": (2.40, 0.67), "NORTHERN DANCER": (1.50, 0.28)
        }
        self.elit_jokeyler = {"H.ÇİZİK", "T.YILDIZ", "G.ÖZÇELİK", "M.KAYA", "N.AVCI", "M.ÇİÇEK", "K.TOKAÇOĞLU", "A.KURŞUN", "Ö.YILDIRIM", "S.KAYA", "GÖKH.GÖKÇE", "E.ÇANKAYA", "M.M.BİLGİN", "M.AKYAVUZ"}

    def yaris_temposu_belirle(self, atlar):
        kacak_adayi = sum(1 for a in atlar if any(k in a.get("stil", "") for k in ["Kaçak", "Ön Grup", "Önde"]))
        if kacak_adayi >= 3:
            return "YÜKSEK SÜRATLİ (Sprinterlere Yarar)"
        elif kacak_adayi == 2:
            return "ORTA TEMPOLU (Dengeli Gidişat)"
        return "AĞIR TEMPOLU (Kaçak ve Ön Grup Avantajlı)"

    def tahmini_bitiris_derecesi(self, irk, pist, mesafe, atlar):
        snler = [a["derece_sn"] for a in atlar if a.get("derece_sn")]
        if snler:
            hedef_sn = (min(snler) * 0.65) + ((sum(snler) / len(snler)) * 0.35)
        else:
            birim = 6.08 if irk == "İngiliz" else 6.72
            hedef_sn = (mesafe / 100.0) * birim
        return f"{int(hedef_sn // 60)}.{hedef_sn % 60:05.2f}", hedef_sn

    def pedigri_hesapla(self, irk, isim, baba, kb, mesafe):
        b_u = re.sub(r"[^A-ZÇĞİÖŞÜ0-9\s]", "", baba.upper()).strip()
        k_u = re.sub(r"[^A-ZÇĞİÖŞÜ0-9\s]", "", kb.upper()).strip()

        is_arap = (b_u in self.arap_orijin or k_u in self.arap_orijin) or (irk == "Arap" and not any(k in b_u or k in k_u for k in self.ingiliz_aygir))
        if is_arap:
            bi = self.arap_orijin.get(b_u)
            ki = self.arap_orijin.get(k_u)
            hiz = (bi["hiz"] * 0.65 if bi else 74 * 0.65) + (ki["hiz"] * 0.35 if ki else 72 * 0.35)
            day = (bi["dayaniklilik"] * 0.65 if bi else 74 * 0.65) + (ki["dayaniklilik"] * 0.35 if ki else 72 * 0.35)
            tip = bi["tip"] if bi else (ki["tip"] if ki else "Dengeli/Orta")
            puan = (hiz * 0.75 + day * 0.25) if mesafe <= 1400 else ((hiz * 0.5 + day * 0.5) if mesafe <= 1700 else (hiz * 0.25 + day * 0.75))
            return f"{tip} (H:{int(hiz)}/D:{int(day)})", round(puan, 1)

        bv = next((v for k, v in self.ingiliz_aygir.items() if k in b_u), None)
        kv = next((v for k, v in self.ingiliz_aygir.items() if k in k_u), None)
        if bv and kv:
            b_di, b_cd = bv
            k_di, k_cd = kv
            di = round((b_di * 0.65) + (k_di * 0.35), 2)
            cd = round((b_cd * 0.65) + (k_cd * 0.35), 2)
            src = "CdR-Tam"
        elif bv:
            di, cd = bv
            src = "CdR-Baba"
        elif kv:
            di, cd = kv
            src = "CdR-Anne"
        else:
            # Bilinmeyen yerli aygirlarda isim/orijin karmasindan dengeli Dosage uret
            h_val = sum(ord(c) for c in (b_u + k_u)) % 90
            di = round(1.25 + (h_val / 100.0), 2)
            cd = round(0.15 + (h_val / 200.0), 2)
            src = "CdR-Orijin"

        if mesafe <= 1400:
            puan = 94.0 if di >= 2.1 else (80.0 if di >= 1.5 else 60.0)
        elif mesafe <= 1800:
            puan = 92.0 if 1.3 <= di <= 2.2 else 74.0
        else:
            puan = 95.0 if di <= 1.25 and cd <= 0.22 else (76.0 if di <= 1.65 else 52.0)
        return f"DI:{di:.2f} CD:{cd:+.2f} [{src}]", puan

    def at_puanla(self, at, kosu_bilgisi, tempo, hedef_sn):
        stil = at.get("stil", "Bilgi Yok")
        mesafe = kosu_bilgisi["mesafe"]
        irk = kosu_bilgisi["irk"]

        # 1. TEMPO & STIL UYUMU (%30)
        if "YÜKSEK SÜRATLİ" in tempo:
            if "Bekleme" in stil or "Sprinter" in stil: tempo_p = 95.0
            elif "Orta" in stil: tempo_p = 78.0
            elif "Ön Grup" in stil: tempo_p = 60.0
            else: tempo_p = 48.0
        elif "AĞIR TEMPOLU" in tempo:
            if "Kaçak" in stil: tempo_p = 96.0
            elif "Ön Grup" in stil: tempo_p = 86.0
            elif "Orta" in stil: tempo_p = 68.0
            else: tempo_p = 52.0
        else:
            tempo_p = 84.0 if ("Ön Grup" in stil or "Orta" in stil) else 72.0

        # 2. HIZ-DAYANIKLILIK / PEDIGRI (%25)
        ped_etiket, ped_p = self.pedigri_hesapla(irk, at["isim"], at.get("baba", ""), at.get("kisrak_babasi", ""), mesafe)

        # 3. DERECE PUANI (%20)
        d_str = at.get("derece", "Bilgi Yok")
        d_sn = at.get("derece_sn")
        if d_sn:
            fark = hedef_sn - d_sn
            derece_p = max(40.0, min(100.0, 82.0 + (fark * 15.0)))
        else:
            derece_p = ped_p * 0.90

        # 4. JOKEY & KILO PUANI (%15)
        jokey = at.get("jokey", "").upper().strip()
        jokey_p = 84.0 if jokey in self.elit_jokeyler else 68.0
        uyum = at.get("jokey_uyum", "")
        if "/" in uyum:
            try:
                k, b = map(int, uyum.split("/"))
                if b > 0:
                    jokey_p = min(100.0, jokey_p + (k / b) * 35.0)
            except Exception:
                pass
        try:
            kl = float(str(at.get("kilo", "58")).replace(",", "."))
            if kl <= 54.0: jokey_p = min(100.0, jokey_p + 8.0)
            elif kl >= 61.5: jokey_p = max(40.0, jokey_p - 8.0)
        except Exception:
            pass

        # 5. SON YARIS FORMU (%10)
        son = [int(x) for x in at.get("son_yarislar", "").split() if x.isdigit()]
        s_map = {1: 100, 2: 86, 3: 74, 4: 62, 5: 52, 0: 25}
        form_p = (sum(s_map.get(s, 36) for s in son[-5:]) / len(son[-5:])) if son else 45.0

        taki_bonus = 3.0 if "DEĞİŞİKLİK" in at.get("taki", "") else 0.0
        toplam = min(100.0, (tempo_p * 0.30) + (ped_p * 0.25) + (derece_p * 0.20) + (jokey_p * 0.15) + (form_p * 0.10) + taki_bonus)
        return {
            "pedigri_etiket": ped_etiket,
            "stil": stil,
            "derece": d_str,
            "kazanma_puani": round(toplam, 1)
        }
