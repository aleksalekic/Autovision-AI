import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import torch
torch.set_num_threads(1)
import sys  
import json 
import os   
from PyQt6.QtWidgets import (
    QApplication,    
    QWidget,         
    QVBoxLayout,     
    QPushButton,     
    QLabel,          
    QFileDialog,     
    QLineEdit,       
    QStackedWidget,  
    QFrame           
)
from PyQt6.QtGui import (
    QPixmap,         
    QFont            
)
from PyQt6.QtCore import (
    Qt               
)
from ultralytics import YOLO 

USERS_FILE = "users.json"

INSTRUKCIJE = {
    0: "STOP! Obavezno se zaustavite i proverite saobraćaj pre nastavka.",
    1: "USTUPITE PRVENSTVO! Usporite i propustite vozila na putu sa prvenstvom prolaza.",
    2: "OPASNOST! Povećajte pažnju i prilagodite vožnju uslovima na putu.",
    3: "ODRON! Moguće je kamenje na kolovozu, budite spremni na iznenadne prepreke.",
    4: "RASKRSNICA! Imate prvenstvo prolaza, ali pratite kretanje ostalih vozila.",
    5: "DIVLJAČ! Smanjite brzinu, moguća je pojava životinja na kolovozu.",
    6: "DECA! Smanjite brzinu i budite spremni na iznenadno kočenje kod škola/parkova.",
    7: "PEŠAČKI PRELAZ! Usporite i budite spremni da propustite pešake.",
    8: "NERAVNINE! Usporite, ispred je ležeći policajac ili oštećenje kolovoza.",
    9: "KRUŽNI TOK! Spremite se za ulazak u kružni tok, pratite vozila s leve strane.",
    10: "DVOSMERNI SAOBRAĆAJ! Budite pažljivi, vozila sada dolaze i iz suprotnog smera.",
    11: "KLIZAV PUT! Smanjite brzinu i izbegavajte naglo kočenje ili skretanje.",
    12: "PRVENSTVO PROLAZA! Nalazite se na glavnom putu, nastavite oprezno.",
    13: "KRIVINE! Očekuje vas serija opasnih krivina, prilagodite brzinu.",
    14: "RADOVI! Pratite privremenu signalizaciju i budite spremni na suženja puta.",
    15: "KRIVINA DESNO! Usporite pre ulaska u oštru krivinu udesno.",
    16: "KRIVINA LEVO! Usporite pre ulaska u oštru krivinu ulevo.",
    17: "AUTOPUT! Ulazite na put rezervisan za motorna vozila, pratite pravila autoputa.",
    18: "JEDNOSMERNA ULICA! Krećite se samo u smeru koji znak pokazuje.",
    19: "PARKING! Ovde možete bezbedno zaustaviti ili parkirati svoje vozilo.",
    20: "PEŠACI! Očekujte pešački prelaz, pratite kretanje ljudi pored puta.",
    21: "AUTOBUS! Pazite na ulazak/izlazak putnika i kretanje autobusa.",
    22: "ZABRANJENO STAJANJE! Ovde ne smete zaustavljati ni parkirati vozilo.",
    23: "BEZ PRETICANJA! Zabranjeno preticanje svih motornih vozila osim motocikala bez prikolice.",
    24: "ZABRANJENO POLUKRUŽNO! Ne vršite okretanje vozila u suprotan smer.",
    25: "SKRETANJE DESNO ZABRANJENO! Izaberite drugi smer, ovde nije dozvoljeno skretanje udesno.",
    26: "SKRETANJE LEVO ZABRANJENO! Zabranjeno je skretanje ulevo na ovoj raskrsnici.",
    27: "ZABRANJEN SMER! Ne ulazite u ovu ulicu, saobraćaj je dozvoljen samo iz suprotnog smera.",
    28: "ZABRANJENO PARKIRANJE! Dozvoljeno je samo kratko zaustavljanje do 3 minuta.",
    29: "MAX 100 km/h! Ne prelazite brzinu od 100 kilometara na čas.",
    30: "MAX 120 km/h! Maksimalna dozvoljena brzina je 120 kilometara na čas.",
    31: "MAX 20 km/h! Zona usporenog saobraćaja, ograničenje 20 kilometara na čas.",
    32: "MAX 30 km/h! Ograničite brzinu na najviše 30 kilometara na čas.",
    33: "MAX 40 km/h! Prilagodite brzinu na maksimalnih 40 kilometara na čas.",
    34: "MAX 50 km/h! Vozite brzinom do 50 kilometara na čas.",
    35: "MAX 60 km/h! Ograničenje brzine je 60 kilometara na čas.",
    36: "MAX 80 km/h! Ne vozite brže od 80 kilometara na čas.",
    37: "OBILAŽENJE DESNO! Obavezno prođite sa desne strane prepreke ili ostrva.",
    38: "OBILAŽENJE LEVO! Obavezno prođite sa leve strane prepreke ili ostrva.",
    39: "SAMO PRAVO! Dozvoljeno kretanje isključivo u smeru pravo.",
    40: "PRAVO ILI DESNO! Dozvoljeno kretanje pravo ili skretanje udesno.",
    41: "PRAVO ILI LEVO! Dozvoljeno kretanje pravo ili skretanje ulevo.",
    42: "SKRENITE DESNO! Obavezan smer skretanja udesno na prvoj raskrsnici.",
    43: "SKRENITE LEVO! Obavezan smer skretanja ulevo na prvoj raskrsnici.",
    44: "KRUŽNI TOK! Obavezno kretanje u smeru kazaljke na satu u kružnom toku."
}

STYLE_SHEET = """
    QWidget

        background-color: #100c35; /* Tamno plava pozadina glavnog prozora */
    }
    QFrame

        background-color: rgba(216, 224, 254, 0.05); /* Prozirna siva pozadina za karticu sa tekstom */
        border-radius: 20px; /* Zaobljeni uglovi kartice */
        border: 1px solid rgba(216, 224, 254, 0.1); /* Suptilna ivica */
    }
    QLabel { color: #ffffff; font-family: 'Segoe UI', sans-serif; } /* Globalni stil za labele */

    QLineEdit {
        padding: 15px;
        border-radius: 12px;
        background-color: #d8e0fe; /* Svetlo plava pozadina za polja za unos */
        color: #100c35; /* Tamna boja slova u poljima */
        font-size: 14px;
        border: none;
    }

    QPushButton

        background-color: #fd515f; /* Crvena boja za glavne tastere */
        color: #ffffff;
        font-weight: bold;
        padding: 16px;
        border-radius: 12px;
        font-size: 15px;
        border: none;
    }
    QPushButton

    QPushButton

        background-color: transparent; /* Providna pozadina za sekundarne tastere */
        color: #d8e0fe;
        font-weight: bold;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid 

    }
    QPushButton

    QLabel

    QLabel

"""

class AutoVisionAI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AutoVision AI") 
        self.setFixedSize(420, 820) 
        self.setObjectName("GlavniProzor") 
        self.setStyleSheet(STYLE_SHEET) 

        try:
            self.model = YOLO("best.pt") 

        except:
            print("Model nije pronađen.") 

        self.stack = QStackedWidget()
        layout = QVBoxLayout(self) 
        layout.addWidget(self.stack) 
        layout.setContentsMargins(0, 0, 0, 0) 

        self.setup_prijava() 
        self.setup_registracija() 
        self.setup_analiza() 
        self.stack.setCurrentIndex(0)

    def load_db(self):
        if not os.path.exists(USERS_FILE): return {} 

        try:
            with open(USERS_FILE, 'r') as f:
                sadrzaj = f.read().strip()
                if not sadrzaj: return {} 

                return json.loads(sadrzaj) 

        except (json.JSONDecodeError, IOError):
            return {} 

    def save_db(self, data):
        with open(USERS_FILE, 'w') as f:
            json.dump(data, f) 

    def setup_prijava(self):
        page = QWidget() 

        vbox = QVBoxLayout(page) 
        vbox.setContentsMargins(45, 80, 45, 45) 

        naslov = QLabel("AutoVision AI")
        naslov.setStyleSheet("font-size: 44px; font-weight: 900; letter-spacing: -2px;")

        sub = QLabel("Smart Traffic Solutions")
        sub.setObjectName("Podnaslov")

        self.u_in = QLineEdit(); self.u_in.setPlaceholderText("Korisničko ime")
        self.p_in = QLineEdit(); self.p_in.setPlaceholderText("Lozinka")
        self.p_in.setEchoMode(QLineEdit.EchoMode.Password) 

        btn_l = QPushButton("PRIJAVI SE"); btn_l.setObjectName("GlavnoBtn")
        btn_l.clicked.connect(self.handle_login) 

        btn_r = QPushButton("REGISTRUJ SE"); btn_r.setObjectName("SporednoBtn")
        btn_r.clicked.connect(lambda: self.stack.setCurrentIndex(1)) 

        vbox.addWidget(naslov, alignment=Qt.AlignmentFlag.AlignCenter)
        vbox.addWidget(sub, alignment=Qt.AlignmentFlag.AlignCenter)
        vbox.addSpacing(60)
        vbox.addWidget(self.u_in); vbox.addSpacing(15)
        vbox.addWidget(self.p_in); vbox.addSpacing(35)
        vbox.addWidget(btn_l); vbox.addSpacing(15)
        vbox.addWidget(btn_r)
        vbox.addStretch() 

        self.stack.addWidget(page) 

    def setup_registracija(self):
        page = QWidget()
        vbox = QVBoxLayout(page)
        vbox.setContentsMargins(45, 80, 45, 45)

        naslov = QLabel("Novi Nalog"); naslov.setStyleSheet("font-size: 32px; font-weight: bold;")

        self.ru_in = QLineEdit(); self.ru_in.setPlaceholderText("Korisničko ime")
        self.rp_in = QLineEdit(); self.rp_in.setPlaceholderText("Lozinka")
        self.rp_in.setEchoMode(QLineEdit.EchoMode.Password)

        btn_reg = QPushButton("KREIRAJ PROFIL"); btn_reg.setObjectName("GlavnoBtn")
        btn_reg.clicked.connect(self.handle_register)

        btn_nazad = QPushButton("NAZAD"); btn_nazad.setObjectName("SporednoBtn")
        btn_nazad.clicked.connect(lambda: self.stack.setCurrentIndex(0)) 

        vbox.addWidget(naslov); vbox.addSpacing(40)
        vbox.addWidget(self.ru_in); vbox.addSpacing(15)
        vbox.addWidget(self.rp_in); vbox.addSpacing(35)
        vbox.addWidget(btn_reg); vbox.addSpacing(15)
        vbox.addWidget(btn_nazad); vbox.addStretch()
        self.stack.addWidget(page) 

    def setup_analiza(self):
        page = QWidget()
        vbox = QVBoxLayout(page)
        vbox.setContentsMargins(25, 40, 25, 40)

        header = QLabel("ANALIZA PUTA"); header.setStyleSheet("font-size: 22px; font-weight: 900; color: #fd515f;")

        self.up_btn = QPushButton("SKENIRAJ SITUACIJU"); self.up_btn.setObjectName("GlavnoBtn")
        self.up_btn.clicked.connect(self.run_ai)

        self.img_v = QLabel()
        self.img_v.setStyleSheet("background-color: #000; border-radius: 20px; border: 1px solid #d8e0fe;")
        self.img_v.setFixedSize(370, 300); self.img_v.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.card = QFrame(); self.card.setObjectName("Kartica")
        c_lay = QVBoxLayout(self.card)
        self.info = QLabel("Sistem spreman za rad..."); self.info.setObjectName("InstrukcijaTekst")
        self.info.setWordWrap(True) 

        c_lay.addWidget(self.info)

        vbox.addWidget(header, alignment=Qt.AlignmentFlag.AlignCenter); vbox.addSpacing(30)
        vbox.addWidget(self.up_btn); vbox.addSpacing(25)
        vbox.addWidget(self.img_v, alignment=Qt.AlignmentFlag.AlignCenter); vbox.addSpacing(25)
        vbox.addWidget(self.card); vbox.addStretch()

        out = QPushButton("ODJAVA"); out.setObjectName("SporednoBtn")
        out.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        vbox.addWidget(out)

        self.stack.addWidget(page) 

    def handle_login(self):
        db = self.load_db() 

        u, p = self.u_in.text(), self.p_in.text() 

        if u in db and db[u] == p:
            self.stack.setCurrentIndex(2) 

        else:

            self.u_in.setStyleSheet("border: 2px solid #fd515f; background: #d8e0fe;")

    def handle_register(self):
        db = self.load_db()
        u, p = self.ru_in.text(), self.rp_in.text()
        if u and p:
            db[u] = p 

            self.save_db(db) 

            self.stack.setCurrentIndex(0) 

    def run_ai(self):

        path, _ = QFileDialog.getOpenFileName(self, "Izaberi sliku", "", "Slike (*.jpg *.png *.jpeg *.bmp *.webp)")
        if not path: return 

        self.img_v.setPixmap(QPixmap(path).scaled(
            370, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

        res = self.model(path, conf=0.4)[0]

        report = "" 
        seen = set() 

        for box in res.boxes:
            cid = int(box.cls[0]) 

            if cid not in seen:

                msg = INSTRUKCIJE.get(cid, f"Detektovan znak (ID {cid})")

                boja = "#fd515f" if 22 <= cid <= 36 else "#d8e0fe"

                report += f"<div style='color:{boja}; font-weight:bold; font-size:15px; margin-bottom:10px;'>"
                report += f"⚠ {msg} </div>"
                seen.add(cid)

        self.info.setText(report if report else "Put je čist. Nema detektovanih znakova.")

if __name__ == "__main__":
    app = QApplication(sys.argv) 

    app.setFont(QFont("Segoe UI", 10)) 

    win = AutoVisionAI() 

    win.show() 

    sys.exit(app.exec()) 

