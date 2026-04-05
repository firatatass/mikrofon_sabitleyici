import globalPluginHandler
import scriptHandler
import ui
import wx
import os
import subprocess
import json

class GlobalPlugin(globalPluginHandler.GlobalPlugin):

    def __init__(self):
        super(GlobalPlugin, self).__init__()
        self.eklenti_klasoru = os.path.dirname(__file__)
        self.nircmd_yolu = os.path.join(self.eklenti_klasoru, "nircmd.exe")
        self.ayar_dosyasi = os.path.join(self.eklenti_klasoru, "ayarlar.json")
        
        self.sabitleme_aktif = False
        self.hedef_seviye = 80
        self.ayarlari_yukle()
        
        if self.sabitleme_aktif:
            wx.CallLater(1000, self.kontrol_dongusu)

    def ayarlari_yukle(self):
        if os.path.exists(self.ayar_dosyasi):
            try:
                with open(self.ayar_dosyasi, "r") as f:
                    ayarlar = json.load(f)
                    self.sabitleme_aktif = ayarlar.get("aktif", False)
                    self.hedef_seviye = ayarlar.get("seviye", 80)
            except:
                pass

    def ayarlari_kaydet(self):
        try:
            with open(self.ayar_dosyasi, "w") as f:
                json.dump({"aktif": self.sabitleme_aktif, "seviye": self.hedef_seviye}, f)
        except:
            pass

    def nircmd_calistir(self, komut):
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            subprocess.run([self.nircmd_yolu] + komut, startupinfo=startupinfo)
        except Exception:
            pass

    @scriptHandler.script(
        description="Mikrofon sabitleyiciyi acar veya kapatir.",
        category="Mikrofon Sabitleyici"
    )
    def script_sabitleyiciAcKapat(self, gesture):
        if not self.sabitleme_aktif:
            self.sabitleme_aktif = True
            ui.message(f"Mikrofon sabitleyici yuzde {self.hedef_seviye} seviyesinde acik.")
            self.ayarlari_kaydet()
            self.kontrol_dongusu()
        else:
            self.sabitleme_aktif = False
            ui.message("Mikrofon sabitleyici kapali.")
            self.ayarlari_kaydet()

    @scriptHandler.script(
        description="Sabitlenen mikrofon seviyesini artirir.",
        category="Mikrofon Sabitleyici"
    )
    def script_seviyeArtir(self, gesture):
        if not self.sabitleme_aktif:
            gesture.send()
            return
        if self.hedef_seviye < 100:
            self.hedef_seviye += 5
            ui.message(f"Sabit seviye yuzde {self.hedef_seviye}")
            self.ayarlari_kaydet()
            self.sesi_ayarla(self.hedef_seviye)

    @scriptHandler.script(
        description="Sabitlenen mikrofon seviyesini azaltir.",
        category="Mikrofon Sabitleyici"
    )
    def script_seviyeAzalt(self, gesture):
        if not self.sabitleme_aktif:
            gesture.send()
            return
        if self.hedef_seviye > 0:
            self.hedef_seviye -= 5
            ui.message(f"Sabit seviye yuzde {self.hedef_seviye}")
            self.ayarlari_kaydet()
            self.sesi_ayarla(self.hedef_seviye)

    def sesi_ayarla(self, seviye):
        windows_seviyesi = int((seviye / 100.0) * 65535)
        self.nircmd_calistir(["setsysvolume", str(windows_seviyesi), "default_record"])

    def kontrol_dongusu(self):
        if self.sabitleme_aktif:
            self.sesi_ayarla(self.hedef_seviye)
            wx.CallLater(200, self.kontrol_dongusu)