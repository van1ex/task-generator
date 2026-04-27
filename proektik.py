import sys
import json
import docx
import random
import os.path
import sqlite3
import pypandoc
import requests
from PyQt6 import uic 
from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtGui import QPixmap, QImage, QColor, QTransform
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QFileDialog, QLabel, QMessageBox
# импорт библиотек


class MyWidget(QMainWindow):
    #главное окно
    def __init__(self, llogin1):
        super().__init__()
        uic.loadUi('app.ui', self, llogin1)
        self.setWindowTitle('Генератор ФИМТ задач')
        # инициализация класса
        self.llogin1 = llogin1
        self.number_zadach = 1
        self.nmbr_page = 1
        #добавление пременных и привязка кнопок
        self.prilogin.setText(self.llogin1) 
        self.loadbutton.clicked.connect(self.load)
        self.opisanie1.clicked.connect(self.open_opisanie)
        self.changeButton.clicked.connect(self.change_chisla)
        self.addbaseButton.clicked.connect(self.dobavlka_v_bazy)
        self.addtourButton.clicked.connect(self.tour)
        self.change_task_b.clicked.connect(self.change_task)
        self.subject = ''
        self.classfmt = 0
        #вызов функций
        self.bd()
        self.vybor_avatar()

    def vybor_avatar(self):
        #выбор аватарки
        self.fname1 = QFileDialog.getOpenFileName(self, 'Выбрать кратинку')[0]
        self.original_image1 = QImage(self.fname1)
        self.avatar_pole.setScaledContents(True)
        self.avatar_pole.setPixmap(QPixmap(self.original_image1))

    def open_opisanie(self):
        #открытие окна описания
        self.o = Opisanie()
        self.o.show()
  
    def bd(self):
        #получение задач из базы данных
        con = sqlite3.connect("zadachi.db")
        cur = con.cursor()
        self.result = cur.execute("SELECT * FROM van").fetchall()
        con.close()

    def load(self):
        #проверка выбранных позиций в группе кнопок
        if self.phisrButton.isChecked():
            self.subject = 'physics'
        elif self.matrButton.isChecked():
            self.subject = 'math'
        elif self.infrButton.isChecked():
            self.subject = 'IT'
        if self.class1011Button.isChecked():
            self.classfmt = 1011
        elif self.class89Button.isChecked():
            self.classfmt = 89
        tasks = []
        #вывод задачи
        for i in self.result:
            if i[1] == self.classfmt and i[2] == self.subject:
                tasks.append(i[3])
        self.rndm = random.choice(tasks)      
        self.textEdit.setText(self.rndm)

    def change_task(self):
        url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        payload={
        'scope': 'GIGACHAT_API_PERS'
        }
        headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': '70b9bc98-c2a4-4684-af60-a7c58512b3be',
        'Authorization': 'Basic MTBhMzY5YmItMDY2MC00NGU2LTg0NzAtNWY3M2U4MWQ3OGI2OjA0ZWYwOTIxLTliOWItNGM4ZC1iNDZjLWI5ZGJiYzQyOTRmYg=='
        }
        token = requests.request("POST", url, headers=headers, data=payload, verify=False)
        access_token = token.json()['access_token']

        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
        task = self.rndm
        payload = json.dumps({
        "model": "GigaChat",
        "messages": [
            {
            "role": "user",
            "content": f"Прошу вас пересмотреть эту задачу {task}. Необходимо внести следующие изменения: измени цифры и условие в этой задаче так чтобы уравнение было другое. необходимо вывести только изменённую задачу, не решать её и ничего больше"
            }
        ],
        "stream": False,
        "repetition_penalty": 1
        })
        headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Authorization': f'Bearer {access_token}'
        }
        response = requests.request("POST", url, headers=headers, data=payload, verify=False)
        contente = response.json()['choices'][0]['message']['content']

        text_output1 = pypandoc.convert_text(contente, 'plain', format='latex')

        text_output = pypandoc.convert_text(text_output1, 'plain', format='latex')
        self.rndm = text_output
        self.textEdit.setText(self.rndm)



         
    def change_chisla(self):
        #функция для изменения чисел
        x = self.rndm.split(' ')
        for i in range(len(x)):
            if x[i].isdigit():
                x[i] = str(random.randint(10  ** (len(str(x[i])) - 1), 10 ** len(str(x[i])) - 1))
        self.textEdit.setText(' '.join(x))
        
    def tour(self):
        #функция для добавления задач в word файл
        #и создание нового если такого файла нет
        fil = 'ФИМТ.docx'
        i = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V'}
        text = self.textEdit.toPlainText()
        if os.path.isfile(fil):
            doc = docx.Document(fil)
            doc.add_paragraph(f'{self.number_zadach}. {text}')
            self.number_zadach += 1
            if self.number_zadach == 12:
                doc.add_page_break()
                self.nmbr_page += 1
                doc.add_paragraph(f'ФИМТ, Универс - 2024, тур {i[self.nmbr_page]}')
                self.nmbr_page += 1
                self.number_zadach = 1
            doc.save(f'{fil}')
        else:
            doc = docx.Document()
            doc.add_paragraph(f'ФИМТ, Универс - 2024, тур {i[self.nmbr_page]}')
            doc.add_paragraph(f'{self.number_zadach}. {text}')
            self.number_zadach += 1
            if self.number_zadach == 12:
                doc.add_page_break()
                self.nmbr_page += 1
                doc.add_paragraph(f'ФИМТ, Универс - 2024, тур {i[self.nmbr_page]}')
                self.nmbr_page += 1
                self.number_zadach = 1
            doc.save(f'{fil}')
         
    def dobavlka_v_bazy(self):
        #проверка выбранных позиций задачи
        textik = self.textEdit.toPlainText()
        reshenie = self.textEdit_3.toPlainText()
        otvet = self.textEdit_2.toPlainText()
        if self.phisrButton.isChecked():
            self.subject = 'physics'
        elif self.matrButton.isChecked():
            self.subject = 'math'
        elif self.infrButton.isChecked():
            self.subject = 'IT'
        if self.class1011Button.isChecked():
            self.classfmt = 1011
        elif self.class89Button.isChecked():
            self.classfmt = 89
        #добавленние задачи в базу данных
        con = sqlite3.connect("zadachi.db")
        cur = con.cursor()
        self.result = cur.execute(f"insert into van  (class, subjects, text_zadachi, otvet, reshenie) values('{self.classfmt}', '{self.subject}', '{textik}', '{otvet}', '{reshenie}');")
        con.commit()
        

class DopWindow(QMainWindow):
    #создание входного окна и его инициализация
    def __init__(self):
        super(DopWindow, self).__init__()
        uic.loadUi('untitled.ui', self)
        self.initUI() 

    def initUI(self):
        self.setWindowTitle('Вход')
        #привязка кнопок
        #и получение переменных и подключение картинки
        self.fname = QPixmap('geni.png')
        self.original_image = QImage(self.fname)
        self.label.setScaledContents(True)
        self.label.setPixmap(QPixmap(self.original_image))
        self.reg_button.clicked.connect(self.reg)
        self.vhod_button.clicked.connect(self.vhod)
        self.llogin = self.login.text()
        self.pparol = self.parol.text()
        self.parol.setEchoMode(QLineEdit.EchoMode.Password)

    def vhod(self):
        #функция входа, при правильных данных открывает основное окно
        self.llogin = self.login.text()
        self.pparol = self.parol.text()
        con = sqlite3.connect("people.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM peoples WHERE logins = ? and paroli = ?", (self.llogin, self.pparol,))
        stroka = cur.fetchone()
        if not stroka:
            QMessageBox.warning(self, 'Ошибка','Не найден логин или пароль')
        else:
            self.w2 = MyWidget(self.llogin)
            self.w2.show()
            self.hide()
        con.commit()

    def reg(self):
        #функция регистрации, при правильных данных открывает основное окно
        self.llogin = self.login.text()
        self.pparol = self.parol.text()
        con = sqlite3.connect("people.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM peoples WHERE logins = ?", (self.llogin,))
        stroka = cur.fetchone()
        if self.llogin == '' or self.pparol == '':
            QMessageBox.warning(self, 'Ошибка','Введите логин или пароль')
        elif not stroka:
            self.result = cur.execute(f"insert into peoples (logins, paroli) values('{self.llogin}', '{self.pparol}');")
            self.w2 = MyWidget(self.llogin)
            self.w2.show()
            self.hide()
        else:
            QMessageBox.warning(self, 'Ошибка','Такой логин уже есть')
        con.commit()

    
class Opisanie(QWidget):
    #создание дополнительного окна с описанием кнопок
    def __init__(self):
        super(Opisanie, self).__init__()
        uic.loadUi('opis.ui', self)
        self.initUI() 
        self.setWindowTitle('Помощь')

    def initUI(self):
        self.helpspisok.addItem('На выбор даётся три предмета по которым можно генерировать задачи в окне "выберите предмет"')
        self.helpspisok.addItem('Выберите класс - это окно позволяет выбрать класс соответстввенно уровень сгенирированой задачи')
        self.helpspisok.addItem('Кнопка сгенерировать отвечвет за генерацию задачи в поле вывода')
        self.helpspisok.addItem('Также в поле вывода можно написать свою задачу')
        self.helpspisok.addItem('Кнопка изменить числа меняет числа данной задачи')
        self.helpspisok.addItem('Кнопка добавить в базу отвечает за добавление задачи в базу данных по всем позициям')
        self.helpspisok.addItem('Кнопка добавить в тур добавляет задачу в Word файл')
        
    
if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = DopWindow()
    w.show()
    sys.exit(app.exec())