from tkinter import *
from tkinter import messagebox as mb
from tkinter import filedialog
import os
#test
 #Функции меню
def open_file():
    global app
    k = 0
    if app.btn_loadBHC['text'] == 'ПЕРЕЗАГРУЗКА /\nРЕДАКТИРОВАНИЕ БХК':
        mb.showinfo('ОШИБКА ВВОДА', 'НЕЛЬЗЯ ЗАГРУЗИТЬ ДАННЫЕ ПОСЛЕ ПОДТВЕРЖДЕНИЯ ВВОДА')
    else:
        filepath = filedialog.askopenfilename()
        if filepath != "":
            with open(filepath, "r") as file:
                for i in file:
                    app.dan[0][k].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
                    app.dan[0][k].insert(0, i)
                    k += 1
#Функция открытия руководства
def help():
    path = os.path.normpath('Руководство пользователя EUCP.pdf')#'имя_файла_справки'
    os.startfile(path)
#Функция сохранения БХК в текст-файл
def save_to_file():
    global app
    filepath = filedialog.asksaveasfilename(initialfile="filename.txt",filetypes=(("txt files", "*.txt"),("all files", "*.*")))
    if filepath != "":
        with open(filepath, "w") as file:
            for i in range(26):
                file.write(app.dan[0][i].get())
                file.write('\n')
#Функция ограичения кол-ва вводимых чисел в Entry
def limitSizeDay(dayValue, n):
    value = dayValue.get()
    if len(value) > n : dayValue.set(value[:n]) 
#Функция изменения цвета кнопки при наведении указателя мыши
def on_enter(event, btn):
    if btn['text'] in ["ВЫПОЛНИТЬ ТАКТ", "ВЫПОЛНИТЬ ЦИКЛ", "СТАРТ"]:
         btn['background'] = '#ffaa66' 
    else:
        btn['background'] = '#4db6ac' 
#Функция возврата цвета кнопки при отсутствии указателя мыши
def on_leave(event, btn):                      
    if btn['text'] in ["ВЫПОЛНИТЬ ТАКТ", "ВЫПОЛНИТЬ ЦИКЛ", "СТАРТ"]:
        btn['background'] = '#ff9966' 
    else:
        btn['background'] = '#26a69a'      
class mainWin(Tk):
    def __init__(self):
        super().__init__()
        self.title('УЦВМ')
        self.resizable(0,0)
        w = self.winfo_screenwidth()
        h = self.winfo_screenheight()
        x = int((w-1523)/2)
        y = int((h-784)/2)
        self.geometry('1523x784+{}+{}'.format(x, y))
        self.configure(bg='white')
        # self.iconbitmap("images.ico")
        self.canv = Canvas(self,width=1523,height=784,bg='white')
        self.canv.pack()
        self.razmetka = 1 # определение вида поля ввода команд в БХП
        self.memory = ['' for _ in range(26)] #spicok command
        self.program = ['' for _ in range(26)] #spicok command
        self.mask_prog = [0 for _ in range(26)]
        self.sc = 0 #Значение указателя счётчика команд = адрес ячейки
        self.numb_takt = 0  #номер такта
        self.current_comm = '0000000000000000' #текущая ком
        self.adr_vvod = 0 #номер ячейки адреса начальной команды 
        self.used_reg_adr = 0 #переменная для определеегия использрвания рег.адр. или нет
        self.adr_int = 0 #номер ячейки адреса обработчика прерывани 
        self.base_vvod = 0 #Значение рег.баз вручно
        self.value_akkum = 0 #Значение акк 
        self.value_reg1 = 0 #1-ое cлагаемое
        self.value_reg2 = 0 #2-ое cлагаемое
        self.value_forward = '0000000000000000'     #Значение для пересылки            
        self.addr_forward = '000000'  #Номер ячейки перевода
        self.check_signal = 0
        self.value_flag_int = 0
        self.value_save_sc = 0
        self.value_save_reg_state ='0000'
        self.value_save_akk = 0
        self.check = False #переменная для управления при режиме "автомат", если True to останов выполнения
        self.LST_OPER = ['00001', '00010', '00011', '00100', '00101', '00110', '00111', '01000', '01001', '01010', '01011', '01100', '01101', '01110',
                         '01111', '10000', '10001', '10010', '10011'] #список операторов
        self.LST_VID_ADDR = ['001', '010', '011', '100'] #список видов адресации
        self.wait_flag = BooleanVar(value=False)
        ####БЛОК ПАМЯТИ   
        self.createBHC()
        ####БЛОК АДРЕСАЦИИ
        self.createBA()
        ####БЛОК АЛУ
        self.createBALU()
        ####БЛОК ШИН
        self.createSHINA()
        #MENU
        self.menu = Menu(tearoff=0)
        self.menu.add_command(label="Загрузить из файла", font='Calibri 13',command=open_file)
        self.menu.add_command(label="Сохранить содержимое БХК в файле", font='Calibri 13',command=save_to_file)
        self.menu.add_command(label="Руководство пользователя", font='Calibri 13',command=help)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.canv.bind("<Button-3>", self.popup)
    def createBHC(self):     
        #Исходное значение Дешифратора адреса
        self.desh_adr = self.canv.create_polygon((10, 5),(56,25),(56,730),(10,750),fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt_dsha = self.canv.create_text(33,368, text='ДЕШИФРАТОР  АДРЕСА', font='Arial 11', fill='grey', angle=90)
        #Исходное состояние треугольника-указателя ЯП
        self.triang = [None for _ in range(26)]
        for i in range(26):
            self.triang[i] = self.canv.create_polygon((60,27+i*27),(60,51+i*27),(83,39+i*27),fill='#dddddd',outline='white')
        #Разметка полей ввода в виде кнопки:
        self.rec1 = self.canv.create_rectangle(87, 2, 165, 25, fill='#ffddaa',width=0)
        self.canv.create_text(99, 13, text='Адрес ЯП',anchor=W, font="Arial 9")
        self.btn_change_data_format = Button(self,text='       КОп        |   СА    |   А/Д-1   |     А/Д-2     ', font='Arial 9', width=31, height=0, anchor='w', bg='#FFC8CC',
                 cursor='top_left_corner', activebackground='#ffccff', borderwidth=0, command=self.change_data_format)
        self.btn_change_data_format.place(x=172, y=2)
        self.ln_razm1=self.canv.create_line(244, 10, 244, 725, fill='red',width=2)#Линия, отделяющая КОП от ВА
        self.ln_razm2=self.canv.create_line(284, 10, 284, 725, fill='red',width=2)#Линия, отделяющая А/Д - 1 от А/Д - 2
        self.ln_razm4=self.canv.create_line(334, 10, 334, 725, fill='red',width=2)#Линия, отделяющая ВА от А/Д - 1
        #КНОПКИ АКТИВАЦИИ/ДЕЗАКТИВАЦИИ ЯЧЕЕК ПАМЯТИ:
        self.on_button = [None for _ in range(26)]
        for i in range(26):
            self.on_button[i] = Button(self,width=8,text=f'{i:06b}',bg='#eeeeee',fg='#555555',font=('Courier',11,'bold'),
                                       borderwidth=0, command=lambda i=i: self.switch_mem(self.on_button[i]))
            self.on_button[i].place(x=87, y=27+i*27)
        #Исходные значения областей выделения ЯП:
        self.rect = [None for _ in range(26)]
        for i in range(26):
            self.rect[i] = self.canv.create_rectangle(172, 27+i*27, 395, 54+i*27, outline='white',width=0)
        #ТЕКСТОВЫЕ ПОЛЯ ДЛЯ ВВОДА ДАННЫХ:
        self.dayValue = [StringVar() for _ in range(26)]
        for i in range(26):
            self.dayValue[i].trace('w', lambda *args, i=i: limitSizeDay(self.dayValue[i], 16))
        self.dan_entry = [Entry(self) for _ in range(26)]
        for i in range(26):
            self.dan_entry[i].configure(width=17,font=("Courier",16),insertontime=0,justify=CENTER,bg="#eeeeee",fg='#666666',borderwidth=0,textvariable=self.dayValue[i])
            self.dan_entry[i].insert(0,'0000000000000000')  #Заполнение по умолчанию
            self.dan_entry[i].configure(state='disabled')  
            y_coord = 27 + i*27
            self.dan_entry[i].place(x=172,y=y_coord)
            self.dan_entry[i].bind("<Key>", lambda event, i=i:self.keep_unchanged_entry_or_fill_only_0_1(event, self.dan_entry[i]))
        #КНОПКА СБРОСА В ИСХОДНОЕ СОСТОЯНИЕ ПОЗИЦИЙ ВЫБОРА АДРЕСА И СОДЕРЖИМОГО ПОЛЕЙ ВООДА ДАННЫХ БХК:
        self.sbros_BHC=Button(self,width=19,height=2,text='СБРОС БХК',font=('Arial',9,'bold'),bg='#26a69a',
                 activebackground='#81c784',fg='white',activeforeground='white',borderwidth=0,
                 state=NORMAL,command=self.sbrBHC) 
        self.sbros_BHC.place(x=87, y=740)   
        self.sbros_BHC.bind("<Enter>", lambda event:on_enter(event, self.sbros_BHC)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.sbros_BHC.bind("<Leave>", lambda event:on_leave(event, self.sbros_BHC)) # Вызов функции возврата цвета кнопки при отсутствии на ней указателя мыши
        #КНОПКА ЗАГРУЗКИ ПРОГРАММЫ
        self.btn_loadBHC = Button(self, width=19, text='ПОДТВЕРЖДЕНИЕ\nВВОДА', font=('Arial',9,'bold'), bg='#26a69a',activebackground='#81c784',
                fg='white',activeforeground='white',borderwidth=0,state=NORMAL,command=self.vvod_or_perezagr)
        self.btn_loadBHC.place(x=255,y=740)
        self.btn_loadBHC.bind("<Enter>", lambda event:on_enter(event, self.btn_loadBHC)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.btn_loadBHC.bind("<Leave>", lambda event:on_leave(event, self.btn_loadBHC)) # Вызов функции возврата цвета кнопки при отсутствии на ней указателя мыши
        self.check_dan = [True for _ in range(26)] #31
        self.dan = [self.dan_entry, self.rect, self.triang, self.on_button, self.check_dan]
    def createBA(self):
         #УУ. РЕГИСТР КОМАНД:
        self.arr_com = self.canv.create_line(630, 35, 630, 93, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка в Рег.Ком.
        self.lab_r_com = Label(self,width=8,text='Рег.Ком.',font='Arial 10',fg='#666666',bg='white')
        self.lab_r_com.place(x=476,y=72)
        self.rest_r_com = self.canv.create_rectangle(481,96,778,136, outline='#aaaaaa',width=2)#Рамка выделения Рег.Ком
        self.r_com = Label(self,width=18,text='0000000000000000',font='Courier 20',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0)#Заполнение Рег.Ком.
        self.r_com.place(x=485,y=100)
        self.arr_r_com = self.canv.create_line(545, 144, 545, 190, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка КОП в ДШ Ком.
        self.arr_vid_adr = self.canv.create_line(606, 144, 606, 190, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка Вид Адресации arr_vid_adr, lin1a
        self.arr_sch_com4 = self.canv.create_line(841, 174, 841, 266, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка к Сч.Ком.
        self.lin1 = self.canv.create_line(506, 142, 581, 142, fill='#dddddd',width=4)#Линия считывания КОП
        self.lin1a = self.canv.create_line(585, 142, 628, 142, fill='#dddddd',width=4)#Линия считывания Вид Адресации
        self.lin2 = self.canv.create_line(632, 142, 694, 142, fill='#dddddd',width=4)#Линия считывания А1
        self.lin3 = self.canv.create_line(694, 142, 757, 142, fill='#dddddd',width=4)#Линия считывания А2
        self.lin4 = self.canv.create_line(670, 144, 670, 178, fill='#dddddd',width=6)
        self.lin5 = self.canv.create_line(668, 176, 844, 176, fill='#dddddd',width=6)
        self.arr_lin5 = self.canv.create_line(844, 176, 945, 176, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка с А1
        self.arr_lin6 = self.canv.create_line(725, 157, 945, 157, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелска с А2
        self.lin7 = self.canv.create_line(727, 144, 727, 160, fill='#dddddd',width=6)
        #УУ. ДЕШИФРАТОР КОП:
        self.desh_com = self.canv.create_rectangle(476, 196, 760, 260, fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt24 = self.canv.create_text(620,228,text='ДЕШИФРАТОР КОДА ОПЕРАЦИИ',fill='grey',justify=CENTER,font='Arial 10')
         ##Исходное состояние стрелок дешифратора КОП:
        self.arrowDC_1 = self.canv.create_line(483, 263, 483, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_2 = self.canv.create_line(498, 263, 498, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_3 = self.canv.create_line(513, 263, 513, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_4 = self.canv.create_line(528, 263, 528, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_5 = self.canv.create_line(543, 263, 543, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_6 = self.canv.create_line(558, 263, 558, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_7 = self.canv.create_line(573, 263, 573, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_8 = self.canv.create_line(588, 263, 588, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_9 = self.canv.create_line(603, 263, 603, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_10 = self.canv.create_line(618, 263, 618, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_11 = self.canv.create_line(633, 263, 633, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_12 = self.canv.create_line(648, 263, 648, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_13 = self.canv.create_line(663, 263, 663, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_14 = self.canv.create_line(678, 263, 678, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_15 = self.canv.create_line(692, 263, 692, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_16 = self.canv.create_line(708, 263, 708, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_17 = self.canv.create_line(723, 263, 723, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_18 = self.canv.create_line(738, 263, 738, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        self.arrowDC_19 = self.canv.create_line(753, 263, 753, 298, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 4')
        #УУ. БЛОК МИКРООПЕРАЦИЙ
        self.rect23 = self.canv.create_rectangle(476, 300, 760, 458, fill='#f5f5f5',outline='#aaaaaa',width=2)#Прямоугольник, заливка
        self.arr_rect23 = self.canv.create_line(474, 380, 445, 380, fill='#dddddd',width=14,arrow=LAST,arrowshape='20 20 6')
        self.txt23 = self.canv.create_text(620, 380, text='БЛОК УПРАВЛЕНИЯ ОПЕРАЦИЯМИ',fill='grey',justify=CENTER, font='Arial 10')
        self.arr_int_rect23 = self.canv.create_line(788, 365, 762, 365, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Стрелка из контроллера прер
        self.iz_control_int = Label(self,width=7,text='Кнтр.Пр.',font='Arial 9',fg='#666666',bg='white').place(x=790,y=354)#Надпись к стрелке
        self.arr_sost = self.canv.create_line(788, 385, 762, 385, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Стрелка из Рег.Сост
        self.iz_r_sost = Label(self,width=4,text='Рег.С',font='Arial 9',fg='#666666',bg='white').place(x=790,y=374)#Надпись к стрелке
        self.lb_oper = Label(self,text='',width=28,font='Arial 10',bg='#F6F6F6',fg='#993333',relief=GROOVE,bd=0,anchor=W)#,justify=LEFT
        self.lb_oper.place(x=520,y=317)
        self.lb_adresat = Label(self,text='',width=22,font='Arial 10',bg='#F6F6F6',fg='#993333',relief=GROOVE,bd=0,anchor=W)#,justify=LEFT
        self.lb_adresat.place(x=520,y=337)
        #Номер Команд
        self.comm_1 = self.canv.create_text(483, 308, text='01',fill="#f5f5f5",font='Arial 6')
        self.comm_2 = self.canv.create_text(498, 308, text='02',fill="#f5f5f5",font='Arial 6')
        self.comm_3 = self.canv.create_text(513, 308, text='03',fill='#f5f5f5',font='Arial 6')
        self.comm_4 = self.canv.create_text(528, 308, text='04',fill='#f5f5f5',font='Arial 6')
        self.comm_5 = self.canv.create_text(543, 308, text='05',fill='#f5f5f5',font='Arial 6')
        self.comm_6 = self.canv.create_text(558, 308, text='06',fill='#f5f5f5',font='Arial 6')
        self.comm_7 = self.canv.create_text(573, 308, text='07',fill='#f5f5f5',font='Arial 6')
        self.comm_8 = self.canv.create_text(588, 308, text='08',fill='#f5f5f5',font='Arial 6')
        self.comm_9 = self.canv.create_text(603, 308, text='09',fill='#f5f5f5',font='Arial 6')
        self.comm_10 = self.canv.create_text(618, 308, text='10',fill='#f5f5f5',font='Arial 6')
        self.comm_11 = self.canv.create_text(633, 308, text='11',fill='#f5f5f5',font='Arial 6')
        self.comm_12 = self.canv.create_text(648, 308, text='12',fill='#f5f5f5',font='Arial 6')
        self.comm_13 = self.canv.create_text(663, 308, text='13',fill='#f5f5f5',font='Arial 6')
        self.comm_14 = self.canv.create_text(678, 308, text='14',fill='#f5f5f5',font='Arial 6')
        self.comm_15 = self.canv.create_text(693, 308, text='15',fill='#f5f5f5',font='Arial 6')
        self.comm_16 = self.canv.create_text(708, 308, text='16',fill='#f5f5f5',font='Arial 6')
        self.comm_17 = self.canv.create_text(723, 308, text='17',fill='#f5f5f5',font='Arial 6')
        self.comm_18 = self.canv.create_text(738, 308, text='18',fill='#f5f5f5',font='Arial 6')
        self.comm_19 = self.canv.create_text(753, 308, text='19',fill='#f5f5f5',font='Arial 6')
        #УУ. ДЕШИФРАТОР СЧЕТЧИКА ТАКТОВ:
        self.rect22 = self.canv.create_rectangle(488, 500, 748, 564, fill='#f5f5f5',outline='#aaaaaa',width=2)#ДЕШИФРАТОР СЧЁТЧИКА ТАКТОВ
        self.txt22 = self.canv.create_text(618, 530, text='ДЕШИФРАТОР СЧЁТЧИКА ТАКТОВ',fill='grey',justify=CENTER, font='Arial 10')
        #УУ. Стрелки дешифратора счётчика тактов:
        self.arrow1 = self.canv.create_line(500, 495, 500, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow2 = self.canv.create_line(534, 495, 534, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow3 = self.canv.create_line(568, 495, 568, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow4 = self.canv.create_line(602, 495, 602, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow5 = self.canv.create_line(636, 495, 636, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow6 = self.canv.create_line(670, 495, 670, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow7 = self.canv.create_line(704, 495, 704, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.arrow8 = self.canv.create_line(738, 495, 738, 460, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 8')
        self.num_1 = self.canv.create_text(500, 444, text='1',fill="#f5f5f5",font='Arial 12')
        self.num_2 = self.canv.create_text(534, 444, text='2',fill='#f5f5f5',font='Arial 12')
        self.num_3 = self.canv.create_text(568, 444, text='3',fill='#f5f5f5',font='Arial 12')
        self.num_4 = self.canv.create_text(602, 444, text='4',fill='#f5f5f5',font='Arial 12')
        self.num_5 = self.canv.create_text(636, 444, text='5',fill='#f5f5f5',font='Arial 12')
        self.num_6 = self.canv.create_text(670, 444, text='6',fill='#f5f5f5',font='Arial 12')
        self.num_7 = self.canv.create_text(704, 444, text='7',fill='#f5f5f5',font='Arial 12')
        self.num_8 = self.canv.create_text(738, 444, text='8',fill='#f5f5f5',font='Arial 12')
        #УУ. ОТОБРАЖЕНИЕ СЧЁТЧИКА ТАКТОВ:
        self.shc = Label(self, text='Сч.Т.',font='Arial 10',bg='white',fg='#616161')
        self.shc.place(x=540,y=616)
        self.rect_shc_tkt = self.canv.create_rectangle(578,610, 653, 642, outline='#aaaaaa', width=2)
        self.shc_tkt = Label(self,width=5,text='0000',font='Courier 18',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE, bd=0)
        self.shc_tkt.place(x=580,y=612)
        self.arrow9 = self.canv.create_line(617, 605, 617, 565, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка от сч.тактов                                       
       #СЕКЦИЯ РЕЖИМОВ ВЫПОЛНЕНИЯ
        self.canv.create_rectangle(476, 662, 761, 772, outline='#cccccc', width=2)
        self.rej_vyp = Label(self,width=17,text='Режим  выполнения',font='Arial 10',fg='#aaaaaa',bg='white').place(x=548,y=648)
        self.avt_rest = self.canv.create_rectangle(485, 673, 565, 713, outline='white', width=2)
        self.tact_rest = self.canv.create_rectangle(579, 673, 659, 713, outline='#26a69a', width=2)
        self.cikl_rest = self.canv.create_rectangle(673, 673, 753, 713, outline='white', width=2)
        switch_variable = StringVar(value="ТАКТ")
        self.avt_btn = Radiobutton(self,text="АВТОМАТ",font=('Arial',10,'bold'),variable=switch_variable, indicatoron=False,
                                    value="АВТ",width=9,height=2,bg='#26a69a',fg='white',bd=0, command= lambda: self.switch_rezim(self.avt_btn))
        self.avt_btn.place(x=486,y=674)
        self.tact_btn = Radiobutton(self, text="ТАКТЫ",font=('Arial',10,'bold'), variable=switch_variable, indicatoron=False,
                                 value="ТАКТ", width=9,height=2,bg='white', fg='#26a69a',bd=0,command=lambda: self.switch_rezim(self.tact_btn))
        self.tact_btn.place(x=580,y=674)
        self.cikl_btn = Radiobutton(self,text="ЦИКЛЫ",font=('Arial',10,'bold'),variable=switch_variable,indicatoron=False,
                                    value="ЦИКЛ",width=9,height=2,bg='#26a69a',fg='white',bd=0, command=lambda: self.switch_rezim(self.cikl_btn))
        self.cikl_btn.place(x=674,y=674)
        self.btn_run_prog = Button(self,text= 'ВЫПОЛНИТЬ ТАКТ',font=('Arial',10,'bold'),width=32,height=2,bg='#ff9966',fg='white',bd=0,activebackground='#ffcc66',
                 activeforeground='white',state=DISABLED, command=self.run)
        self.btn_run_prog.place(x=488,y=724)
        self.btn_run_prog.bind("<Enter>", lambda event:on_enter(event, self.btn_run_prog)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.btn_run_prog.bind("<Leave>", lambda event:on_leave(event, self.btn_run_prog))
        #УУ. СЧЁТЧИК КОМАНД:
        self.arr_sch_com1 = self.canv.create_line(850, 405, 850, 305, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка из рег Адр в Сч ком 
        self.line_sch_com2 = self.canv.create_line(763, 336, 823, 336, fill='#dddddd',width=6)#Стрелка из УУ в СчКом
        self.arr_sch_com2 = self.canv.create_line(820, 334, 820, 304, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка из УУ в СчКом
        self.arr_sch_com3 = self.canv.create_line(910, 287, 947, 287, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 6')#Стрелка из СчКом в АдрШин
        self.rest_sch_com = self.canv.create_rectangle(787,269,907,303, outline='#aaaaaa',width=2)#Рамка СчКом
        self.lab_sch_com = Label(self,width=6,text='Сч.Ком.',font='Arial 9',fg='#666666',bg='white')#Надпись
        self.lab_sch_com.place(x=862,y=245)
        self.sch_comand = Label(self,width=8,text='000000',font='Courier 18',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0)#Поле СчКом
        self.sch_comand.place(x=790,y=272)
        #УУ. Блок адресации:
        self.dayValueRegAdr = StringVar()
        self.dayValueRegAdr.trace('w', lambda *args, dayValue= self.dayValueRegAdr, n=6: limitSizeDay(self.dayValueRegAdr, 6))
        self.reg_adr = Entry(self,width=8,font='Courier 18',fg='#666666',insertontime=0,justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0,textvariable=self.dayValueRegAdr)#РегАдр
        self.reg_adr.insert(0,'000000')#Заполнение по умолчанию
        self.reg_adr.configure(state="disabled")
        self.reg_adr.place(x=788,y=411)
        self.reg_adr.bind("<Key>", lambda event:self.keep_unchanged_entry_or_fill_only_0_1(event, self.reg_adr))
        self.rsc = Label(self, text='Р.Адр',font='Arial 9',bg='white',fg='#616161')
        self.rsc.place(x=882,y=386)
        self.rest_reg_adr = self.canv.create_rectangle(785,408,905,442, outline='#aaaaaa',width=2)#Рамка РегАдр
        self.summat_adr = self.canv.create_polygon((816,507),(862,507),(870,517),(878,507),(924,507),(901,550),(844,550),fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt_sm_adr = self.canv.create_text(870, 527, text='См.Адр',fill='grey',justify=CENTER, font='Arial 10')
        self.val_sm_adr = self.canv.create_text(872, 542, text='',fill='grey',justify=CENTER, font='Arial 12')
        self.arr_iz_schcom = self.canv.create_line(843, 445, 843, 505, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка из Р.Адр в См.Адр
        self.arr_ra_in_shad = self.canv.create_line(908, 427, 947, 427, fill='#dddddd',width=8,arrow=LAST,arrowshape='20 20 6')#Стрелка из Р.Адр в ША
        self.ln_shadr_v_ra = self.canv.create_line(867, 372, 946, 372, fill='#dddddd',width=6)#Линия из шины адр в рег адр
        self.arr_shadr_v_ra = self.canv.create_line(870, 372, 870, 406, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка из шины адр в рег адр
        self.ln_iz_shn_adr = self.canv.create_line(898, 474, 946, 474, fill='#dddddd',width=6)#Линия в сумматор адреса из шины адр
        self.arr_iz_shn_adr = self.canv.create_line(900, 472, 900, 505, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка в сууматор адр из шины адр
        self.arr_v_shn_adr1 = self.canv.create_line(874, 552, 874, 578, fill='#dddddd',width=6)#Стрелка из сумматора в шину адр 1
        self.arr_v_shn_adr2 = self.canv.create_line(872, 576, 946, 576, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка из сумматора в шину адр
        self.arr_vvoda_1 = self.canv.create_line(803, 670, 803, 445, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка ручного ввода в Рег АДр
        self.arr_shadr_v_ra_ = [self.arr_shadr_v_ra, self.ln_shadr_v_ra]#Стрелка из шины адр в рег адр
        self.arr_iz_shn_adr_ = [self.arr_iz_shn_adr, self.ln_iz_shn_adr]#Стрелка в сууматор адр из шины адр
        self.arr_v_shn_adr = [self.arr_v_shn_adr1, self.arr_v_shn_adr2]#Общая стрелка из сумматора в шину адр
        #РЕГ.БАЗЫ
        self.arr_iz_reg_base = self.canv.create_line(898, 604, 946, 604, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка в ША из рег.б
        self.txt_reg_base = self.canv.create_text(837, 580, text='Рег.Б',fill='grey',justify=CENTER, font='Arial 10')
        self.rest_reg_base = self.canv.create_rectangle(820,590,895,622, outline='#aaaaaa',width=2)#Рамка РегБазы
        self.dayValueRegBase = StringVar()
        self.dayValueRegBase.trace('w', lambda *args, dayValue= self.dayValueRegBase, n=6: limitSizeDay(self.dayValueRegBase, 4))
        self.reg_base = Entry(self,width=5,font='Courier 18',fg='#666666',insertontime=0,justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0,textvariable=self.dayValueRegBase)#РегАдр
        self.reg_base.insert(0,'0000')#Заполнение по умолчанию
        self.reg_base.bind("<Key>", lambda event:self.keep_unchanged_entry_or_fill_only_0_1(event, self.reg_base))
        self.reg_base.configure(state="readonly")
        self.reg_base.place(x=822,y=592)
        self.arr_reg_base1 = self.canv.create_line(857, 655, 857, 622, fill='#dddddd',width=6,arrow=LAST,arrowshape='20 20 6')#Стрелка ручного ввода в Рег АДр
        self.arr_reg_base2 = self.canv.create_line(854, 655, 930, 655, fill='#dddddd',width=6)#Стрелка из кнопки рег.б в рег.б 1
        self.arr_reg_base3 = self.canv.create_line(927, 652, 927, 745, fill='#dddddd',width=6)#Стрелка из кнопки рег.б в рег.б 2
        self.arr_reg_base4 = self.canv.create_line(900, 742, 924, 742, fill='#dddddd',width=6)#Стрелка из кнопки рег.б в рег.б 3
        #Кнопка Вкл/Сброса Рег.Адреса:
        self.btn_reg_adr = Button(self,width=14,text='ВКЛ\nРег.Адреса',font=('Arial',10,'bold'),bg='#26a69a',activebackground='#81c784',fg='white',
                        activeforeground='white',borderwidth=0 ,command = lambda: self.sbros_or_aktiviz(self.btn_reg_adr))
        self.btn_reg_adr.place(x=790,y=672)
        self.btn_reg_adr.bind("<Enter>", lambda event:on_enter(event, self.btn_reg_adr)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.btn_reg_adr.bind("<Leave>", lambda event:on_leave(event, self.btn_reg_adr))
        #Кнопка Вкл/Сброса Рег.Баз:
        self.btn_reg_base = Button(self,width=14,text='ВКЛ\nРег.Базы',font=('Arial',10,'bold'),bg='#26a69a',activebackground='#81c784',fg='white',
                        activeforeground='white',borderwidth=0, command = lambda: self.sbros_or_aktiviz(self.btn_reg_base))
        self.btn_reg_base.place(x=790,y=722)
        self.btn_reg_base.bind("<Enter>", lambda event:on_enter(event, self.btn_reg_base)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.btn_reg_base.bind("<Leave>", lambda event:on_leave(event, self.btn_reg_base))
        # Исходное состояние стрелок дешифратора КОП:
        self.arrow_DC = [self.arrowDC_1, self.arrowDC_2, self.arrowDC_3, self.arrowDC_4, self.arrowDC_5, self.arrowDC_6, self.arrowDC_7, self.arrowDC_8, self.arrowDC_9, self.arrowDC_10,
        self.arrowDC_11, self.arrowDC_12, self.arrowDC_13, self.arrowDC_14, self.arrowDC_15, self.arrowDC_16, self.arrowDC_17, self.arrowDC_18, self.arrowDC_19]
        # Исходное состояние стрелок тактов
        self.arrow_takt = [self.arrow1, self.arrow2, self.arrow3, self.arrow4, self.arrow5, self.arrow6, self.arrow7, self.arrow8]
        self.nb_takt = [self.num_1, self.num_2, self.num_3, self.num_4, self.num_5, self.num_6, self.num_7, self.num_8]
        self.nb_comm = [self.comm_1, self.comm_2, self.comm_3, self.comm_4, self.comm_5, self.comm_6, self.comm_7, self.comm_8, self.comm_9,
                        self.comm_10, self.comm_11, self.comm_12, self.comm_13, self.comm_14, self.comm_15, self.comm_16, self.comm_17, self.comm_18, self.comm_19]
    def createBALU(self):
        #АЛУ. БПК:
        self.rest_BPK1 = self.canv.create_rectangle(1098,72,1368,112,fill='#f5f5f5', outline='#aaaaaa',width=2)
        self.txt_BPK1 = self.canv.create_text(1238,92,text='БПК-1',fill='grey',justify=CENTER,font='Arial 12')
        self.arr_BPK1 = self.canv.create_line(1234, 38, 1234, 71, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка с шины в БПК-1
        self.rest_BPK2 = self.canv.create_rectangle(1245,440,1480,480,fill='#f5f5f5', outline='#aaaaaa',width=2)
        self.txt_BPK2 = self.canv.create_text(1360,459,text='БПК-2',fill='grey',justify=CENTER,font='Arial 12')
        self.arr_BPK2 = self.canv.create_line(1360, 481, 1360, 514, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка с БПК-2 в шину
        #arr_BPK1_2 = self.canv.create_line(1345, 134, 1345, 180, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')
        #АЛУ. РЕГИСТРЫ:
        self.rest_reg1 = self.canv.create_rectangle(984,147,1229,181, outline='#aaaaaa',width=2)
        self.arr_reg1 = self.canv.create_line(1120, 113, 1120, 146, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка из БПК в Рег1
        self.lab_reg1 = Label(self,width=6,text='Рег.1',font='Arial 9',fg='#666666',bg='white').place(x=1182,y=125)
        self.zn1_reg1 = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=982,y=125)
        self.zn2_reg1 = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=999,y=125)
        self.reg1 = Label(self,width=17,text='00000000000000000',font='Courier 18',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0)
        self.reg1.place(x=987,y=151)
        self.arr_reg1_s = self.canv.create_line(1120, 182, 1120, 215, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')
        self.arr_reg2 = self.canv.create_line(1345, 113, 1345, 146, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Сделать вместо arr_BPK1_2
        self.rest_reg2 = self.canv.create_rectangle(1240,147,1486,181, outline='#aaaaaa',width=2)
        self.lab_reg2 = Label(self,width=6,text='Рег.2',font='Arial 9',fg='#666666',bg='white').place(x=1440,y=125)
        self.zn1_reg2 = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=1239,y=125)
        self.zn2_reg2 = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=1256,y=125)
        self.reg2 = Label(self,width=17,text='00000000000000000',font='Courier 18',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0)
        self.reg2.place(x=1243,y=151)
        self.arr_reg2_s = self.canv.create_line(1345, 182, 1345, 215, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')
        #АЛУ. СУММАТОР:
        self.summat = self.canv.create_polygon((1038,216),(1220,216),(1236,233),(1252,216),(1420,216),(1346,319),(1126,319),fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt_sumt = self.canv.create_text(1240,268,text='СУММАТОР',fill='grey',justify=CENTER,font='Arial 12')
        self.arr_sumt_akk = self.canv.create_line(1240, 320, 1240, 353, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')
        #АЛУ. АККУМУЛЯТОР:
        self.lab_akkum = Label(self,width=10,text='Акк',font='Arial 9',fg='#666666',bg='white').place(x=1336,y=331)
        self.zn1_akk = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=1108,y=331)
        self.zn2_akk = Label(self,width=2,text='Зн',font='Arial 9',fg='red',bg='white').place(x=1125,y=331)
        self.rest_akkum = self.canv.create_rectangle(1109,354,1390,392, outline='#aaaaaa',width=2)#Аккумулятор рамка
        self.akkum = Label(self,width=17,text='00000000000000000',font='Courier 20',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0)
        self.akkum.place(x=1113,y=358)
        self.arr_akk = self.canv.create_line(1360, 406, 1360, 440, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Стрелка в БПК-2
        self.line_ptrenos2a = self.canv.create_line(968, 404, 1248, 404, fill='#dddddd',width=5)#Горизонтальная стрелка из Акк в Рег-1
        self.line_ptrenos1 = self.canv.create_line(1240, 396, 1240, 407, fill='#dddddd',width=15)#Жирная линия из аккумулятора
        self.line_ptrenos2b = self.canv.create_line(1248, 404, 1368, 404, fill='#dddddd',width=5)#Стрелка в БПК-2
        self.line_ptrenos3 = self.canv.create_line(970, 100, 970, 404, fill='#dddddd',width=5)
        self.line_ptrenos4 = self.canv.create_line(968, 102, 1052, 102, fill='#dddddd',width=5)
        self.line_ptrenos5 = self.canv.create_line(1050, 100, 1050, 146, fill='#dddddd',width=12,arrow=LAST,arrowshape='22 22 8')
        self.ln_akkum_out1 = self.canv.create_line(1120, 396, 1379, 396, fill='#dddddd',width=2)
        #АЛУ. Триггер знака результата и переполнения разрядной сетки
        self.rest_trig = self.canv.create_rectangle(985,353,1085,391,fill='#f5f5f5', outline='#aaaaaa',width=2)
        self.line_trig = self.canv.create_line(1020, 353, 1020, 391, fill='#aaaaaa',width=2)
        self.krug_trig = self.canv.create_oval(993, 362, 1010, 381, outline='#aaaaaa', width=2)
        self.line_in_krug1 = self.canv.create_line(1002, 362, 1002, 381, fill='#aaaaaa',width=2)
        self.line_in_krug2 = self.canv.create_line(993, 372, 1010, 372, fill='#aaaaaa',width=2)
        self.txt_trig1 = self.canv.create_text(1052, 371, text='БПЗР', font='Arial 11',fill='grey',justify=CENTER)#
        self.ln_trig_out = self.canv.create_line(985, 396, 1085, 396, fill='#dddddd',width=2)
        self.arr_trig_out = self.canv.create_line(1033, 396, 1033, 520, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')
        ##Символ "омега":
        self.omega = Label(self, width=1, text='w', font='Symbol 20', bg='white', fg='#aaaaaa')
        self.omega.place(x=1072,y=281)
        self.ln_omega0 = self.canv.create_line(1126, 322, 1002, 322, fill='#dddddd',width=2)
        self.ln_omega1 = self.canv.create_line(1126, 322, 1126, 330, fill='#dddddd',width=2)
        self.ln_omega2 = self.canv.create_line(1113, 330, 1139, 330, fill='#dddddd',width=2)
        self.arr_omega = self.canv.create_line(1003, 322, 1003, 351, fill='#dddddd',width=2,arrow=LAST,arrowshape='16 16 6')
        self.arr_omega2 = self.canv.create_line(1053, 322, 1053, 351, fill='#dddddd',width=2,arrow=LAST,arrowshape='16 16 6')
        self.omega_ = [self.arr_omega, self.arr_omega2, self.ln_omega0, self.ln_omega1, self.ln_omega2]
        #Дешифратор нулевого результата
        self.dsh_nul = self.canv.create_polygon((1050,447),(1220,447),(1195,477),(1078,477),fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt_dsh_nul = self.canv.create_text(1136,461,text='Дш."0"',fill='grey',justify=CENTER,font='Arial 12')
        self.ln_dsh_in1 = self.canv.create_line(1220, 395, 1220, 426, fill='#dddddd',width=3)
        self.ln_dsh_in2 = self.canv.create_line(1136, 424, 1220, 424, fill='#dddddd',width=3)
        self.arr_dsh_in = self.canv.create_line(1137, 424, 1137, 446, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')
        self.ln_dsh_out1 = self.canv.create_line(1136, 478, 1136, 487, fill='#dddddd',width=3)
        self.ln_dsh_out2 = self.canv.create_line(1057, 485, 1136, 485, fill='#dddddd',width=3)
        self.arr_dsh_out = self.canv.create_line(1058, 485, 1058, 520, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')
        #АЛУ. Регистр состояния
        self.rest_r_sost = self.canv.create_rectangle(1007,520,1088,554, outline='#aaaaaa',width=2)
        self.lab_r_sost = Label(self,width=5,text='Рег.С',font='Arial 9',fg='#666666',bg='white').place(x=1066,y=495)
        self.r_sost = Label(self,width=5,text='0000',font='Courier 18',fg='#666666',justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0, pady=2, padx=4)
        self.r_sost.place(x=1009,y=522)
        self.rest_flag_int = self.canv.create_rectangle(1099,520,1138,554, fill='#F6F6F6', outline='#aaaaaa',width=2, tags='btn_int')
        self.lab_flag_int = Label(self,width=4,text='ТрПр',font='Arial 9',fg='#666666',bg='white').place(x=1120,y=495)
        self.txt_flag_int = self.canv.create_text(1118,537,text='0',fill='#666666',justify=CENTER,font='Courier 18', tags='btn_int')
        self.ln_r_sost = self.canv.create_line(980, 539, 1006, 539, fill='#dddddd',width=3)#Сигнал в УУ из Рег.Сост
        self.arr_r_sost = self.canv.create_line(980, 541, 980, 483, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигнал в УУ из Рег.Сост
        self.lb_arr_r_sost = Label(self,width=3,text='УУ',font='Arial 13',fg='#666666',justify=CENTER,bg='white',relief=GROOVE,bd=0)#
        self.lb_arr_r_sost.place(x=967,y=460)
        self.canv.tag_bind("btn_int", "<ButtonPress-1>", self.on_press)
        self.canv.tag_bind("btn_int", "<ButtonRelease-1>",self.on_release)
        #АЛУ. ВыхРег:
        self.arr_ron1 = self.canv.create_line(1270, 552, 1270, 518, fill='#dddddd',width=15,arrow=LAST,arrowshape='28 28 10')#Считывание из Вых.Рег.
        self.arr_ron2 = self.canv.create_line(1312, 552, 1312, 518, fill='#dddddd',width=15,arrow=FIRST,arrowshape='28 28 10')#Запись в Вых.Рег.
        self.rest_ron = self.canv.create_rectangle(1163,554,1444,592, outline='#aaaaaa',width=2)
        self.lab_ron = Label(self,width=8,text='Буф.Рег.',font='Arial 9',fg='#666666',bg='white').place(x=1380,y=530)
        self.zn_ron = Label(self,width=2,text='Зн',font='Arial 10',fg='red',bg='white').place(x=1170,y=530)
        self.dayValueRON = StringVar()
        self.dayValueRON.trace('w', lambda *args, dayValue= self.dayValueRON, n=16: limitSizeDay(self.dayValueRON, 16))
        self.ron = Entry(self,width=17,font='Courier 20',fg='#666666',insertontime=0,justify=CENTER,bg='#F6F6F6',relief=GROOVE,bd=0,textvariable=self.dayValueRON)
        self.ron.insert(0,'0000000000000000')  #Заполнение по умолчанию
        self.ron.configure(state="readonly")
        self.ron.bind("<Key>", lambda event:self.keep_unchanged_entry_or_fill_only_0_1(event, self.ron))
        self.ron.place(x=1167,y=557)
        #Кнопка Вкл/Сброса ВыхРег:
        self.btn_ron = Button(self,width=14,text='ВКЛ\nБуф.Рег.',font=('Arial',10,'bold'),bg='#26a69a',activebackground='#81c784',fg='white',
                        activeforeground='white',borderwidth=0, command = lambda: self.sbros_or_aktiviz(self.btn_ron))
        self.btn_ron.place(x=1385,y=715)
        self.btn_ron.bind("<Enter>", lambda event:on_enter(event, self.btn_ron)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.btn_ron.bind("<Leave>", lambda event:on_leave(event, self.btn_ron))                                    
        #КНОПКА ОБЩЕГО СБРОСА:
        self.sbros_obsch = Button(self,width=14,height=4,text='ОБЩИЙ\nСБРОС',font=('Arial',12,'bold'),bg='#26a69a',
                     activebackground='#81c784',fg='white',activeforeground='white',borderwidth=0, command=self.obs_sbr)
        self.sbros_obsch.bind("<Enter>", lambda event:on_enter(event, self.sbros_obsch)) # Вызов функции изменения цвета кнопки при наведении на неё указателя мыши 
        self.sbros_obsch.bind("<Leave>", lambda event:on_leave(event, self.sbros_obsch))
        self.sbros_obsch.place(x=948,y=673)
        #КОНТРОЛЛЕР ПРЕРЫВАНИЯ:
        self.contr_int = self.canv.create_rectangle(1109, 610, 1370, 664, fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.txt_contr_int = self.canv.create_text(1236,632,text='КОНТРОЛЛЕР ПРЕРЫВАНИЯ',fill='grey',justify=CENTER,font='Arial 10')
        self.txt_adr_int = Label(self,width=15,text='',font='Arial 10',fg='#993333',bg='#f5f5f5')
        self.txt_adr_int.place(x=1173,y=640)
        self.ln_control_int = self.canv.create_line(1050, 635, 1108, 635, fill='#dddddd',width=3)#Сигнал в УУ из Рег.Сост
        self.arr_control_int = self.canv.create_line(1051, 635, 1051, 600, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигнал в УУ из Рег.Сост
        self.lb_arr_control_int = Label(self,width=3,text='УУ',font='Arial 13',fg='#666666',justify=CENTER,bg='white',relief=GROOVE,bd=0)#
        self.lb_arr_control_int.place(x=1018,y=577)
        self.lb_req_int = self.canv.create_text(1435, 635,text='Запрос\nпрерывания',fill='#666666',justify=CENTER,font='Arial 11')
        self.arr_upr6 = self.canv.create_line(1412, 635, 1371, 635, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Упр сигнал к контроллеру прерывания
        #СЕКЦИЯ ВИДОВ ПРЕРЫВАНИЙ
        self.canv.create_rectangle(1102, 700, 1377, 765, outline='#cccccc', width=2)
        self.lb_int = Label(self,width=10,text='Прерывания',font='Arial 10',fg='#aaaaaa',bg='white').place(x=1195,y=688)
        self.rest_int1 = self.canv.create_rectangle(1114, 713, 1194, 755, outline='white', width=2)
        self.rest_int2 = self.canv.create_rectangle(1199, 713, 1279, 755, outline='white', width=2)
        self.rest_int3 = self.canv.create_rectangle(1284, 713, 1364, 755, outline='white', width=2)
        self.btn_int1 = Button(self,text="Прер.1",font=('Arial',10,'bold'),
                                    width=9,height=2,bg='#26a69a',fg='white',bd=0, state='disabled', command=lambda: self.click_int(self.btn_int1))
        self.btn_int1.place(x=1115,y=714)
        self.btn_int2 = Button(self,text="Прер.2",font=('Arial',10,'bold'),
                                    width=9,height=2,bg='#26a69a',fg='white',bd=0, state='disabled', command=lambda: self.click_int(self.btn_int2))
        self.btn_int2.place(x=1200,y=714)
        self.btn_int3 = Button(self, text="Прер.3",font=('Arial',10,'bold'),
                              width=9,height=2,bg='#26a69a',fg='white',bd=0, state='disabled', command=lambda: self.click_int(self.btn_int3))
        self.btn_int3.place(x=1285,y=714)
        self.triang_int1 = self.canv.create_polygon((1140, 685),(1166, 685),(1153,665),fill='#dddddd',outline='white')
        self.triang_int2 = self.canv.create_polygon((1225, 685),(1251, 685),(1238,665),fill='#dddddd',outline='white')
        self.triang_int3 = self.canv.create_polygon((1310, 685),(1336, 685),(1323,665),fill='#dddddd',outline='white')
    def createSHINA(self):
        #Исходное состояние всех шин
        self.shina_upr1 = self.canv.create_line(440, 24, 440, 718, fill='#dddddd',width=5)#Шина управления 1
        self.shina_upr2 = self.canv.create_line(438, 24, 1502, 24, fill='#dddddd',width=5)#Шина управления 2
        self.shina_upr3 = self.canv.create_line(1500, 24, 1500, 598, fill='#dddddd',width=5)#Шина управления 3
        self.u_ = [None for _ in range(26)]
        for i in range(26):
            self.u_[i] = self.canv.create_line(395, 42+i*27, 438, 42+i*27, fill='#dddddd',width=2)
        self.arr_upr1 = self.canv.create_line(1080, 24, 1080, 146, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр Рег-1
        self.arr_upr1a = self.canv.create_line(1280, 24, 1280, 71, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр БПК-1
        self.arr_upr2 = self.canv.create_line(1390, 24, 1390, 146, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр Рег-2
        self.arr_upr3 = self.canv.create_line(1498, 266, 1390, 266, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр сумматором
        self.arr_upr4 = self.canv.create_line(1500, 374, 1394, 374, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр аккум
        self.arr_upr4a = self.canv.create_line(1500, 406, 1430, 406, fill='#dddddd',width=3)#Сигн упр БПК-2 
        self.arr_upr4b = self.canv.create_line(1430, 406, 1430, 439, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Сигн упр БПК-2
        self.arr_upr5 = self.canv.create_line(1502, 572, 1446, 572, fill='#dddddd',width=3,arrow=LAST,arrowshape='16 16 6')#Упр сигнал к Вых.Рег.
        self.shina_adr0 = self.canv.create_line(49, 735, 424, 735, fill='#dddddd',width=3)#Шина адреса 0
        self.shina_adr1 = self.canv.create_line(424, 12, 424, 737, fill='#dddddd',width=5)#Шина адреса 1
        self.shina_adr2 = self.canv.create_line(422, 12, 952, 12, fill='#dddddd',width=5)#Шина адреса 2
        self.shina_adr3 = self.canv.create_line(949, 12, 949, 620, fill='#dddddd',width=5)#Шина адреса 3
        self.adr_ = [None for _ in range(26)]
        for i in range(26):
            self.adr_[i] = self.canv.create_line(395, 38+27*i, 422, 38+27*i, fill='#dddddd',width=2)
        self.shina_dan1 = self.canv.create_line(410, 33, 410, 710, fill='#dddddd',width=5)    #Шина данных 1
        self.shina_dan2 = self.canv.create_line(408, 35, 1511, 35, fill='#dddddd',width=5)    #Шина данных 2
        self.shina_dan3 = self.canv.create_line(1508, 38, 1508, 516, fill='#dddddd',width=5)  #Шина данных 3
        self.shina_dan4 = self.canv.create_line(1260, 516, 1511, 516, fill='#dddddd',width=5) #Шина данных 4
        self.shina_dan5 = self.canv.create_line(957, 33, 957, 186, fill='#dddddd',width=5)    #Шина данных5
        self.dn_ = [None for _ in range(26)]
        for i in range(26):
            self.dn_[i] = self.canv.create_line(395, 34+27*i, 408, 34+27*i, fill='#dddddd',width=2)
        # Исходное состояние всех шин
        self.shina_upr = [self.shina_upr1, self.shina_upr2, self.shina_upr3]
        self.arr_upr = [self.arr_upr1, self.arr_upr1a, self.arr_upr2, self.arr_upr3, self.arr_upr4, self.arr_upr4a, self.arr_upr4b, self.arr_upr5]
        self.shina_adr = [self.shina_adr0, self.shina_adr1, self.shina_adr2, self.shina_adr3]
        self.shina_dan = [self.shina_dan1, self.shina_dan2, self.shina_dan3, self.shina_dan4, self.shina_dan5]
    def on_closing(self):
        if mb.askokcancel('ВЫХОД ИЗ ПРОГРАММЫ', "ВЫ УВЕРЕНЫ, ЧТО ХОТИТЕ ПОКИНУТЬ ПРИЛОЖЕНИЕ?"):
            self.destroy()
    def on_press(self, event):
        if self.sc not in [14, 15, 16, 17, 18, 19, 20, 21, 22, 23] or self.value_flag_int == 0:
            self.canv.move(self.rest_flag_int, 1, 1)
            self.canv.move(self.txt_flag_int, 1, 1)
    def on_release(self, event):
        if self.sc not in [14, 15, 16, 17, 18, 19, 20, 21, 22, 23] or self.value_flag_int == 0:
            if self.value_flag_int == 1:
                self.switch_int('1')
            else:
                self.switch_int('0')
            self.canv.move(self.rest_flag_int, -1, -1)
            self.canv.move(self.txt_flag_int, -1, -1)
    def popup(self,event):  
        x = event.x
        y = event.y
        self.menu.post(event.x_root, event.y_root)
    #Разметка полей ввода в виде кнопки:
    def change_data_format(self):
        global ln_razm3
        self.razmetka += 1
        if self.razmetka==1:
            self.ln_razm1=self.canv.create_line(244, 10, 244, 725, fill='red',width=2)#Линия, отделяющая КОП от ВА
            self.ln_razm2=self.canv.create_line(284, 10, 284, 725, fill='red',width=2)#Линия, отделяющая А/Д - 1 от А/Д - 2
            self.ln_razm4=self.canv.create_line(334, 10, 334, 725, fill='red',width=2)#Линия, отделяющая ВА от А/Д - 1
            self.canv.delete(ln_razm3)
            self.btn_change_data_format.config(text='       КОп        |   СА    |   А/Д-1   |     А/Д-2     ', bg='#FFC8CC')
        if self.razmetka==2:
            self.canv.delete(self.ln_razm4)
            self.btn_change_data_format.config(text='       КОп        |   СА    |            А/Д            ', bg='#E1FFC8')
        if self.razmetka==3:
            self.canv.delete(self.ln_razm2)
            self.btn_change_data_format.config(text='       КОп        |                                     ',bg='#CFD5FF')
        if self.razmetka == 4:
            ln_razm3=self.canv.create_line(193, 10, 193, 725, fill='red',width=2)#Линия, отделяющая Знаковый разряд
            self.canv.delete(self.ln_razm1)
            self.btn_change_data_format.config(text='Зн |                       Данные                       ',bg='#F3C2FF')
            self.razmetka =0 
    #ФУНКЦИИ ВЫБОРА, АКТИВАЦИИ И ДЕЗАКТИВАЦИИ ЯЧЕЕК ПАМЯТИ ДЛЯ ВВОДА ДАНЫХ
    def switch_mem(self, button):
        for i in range(26):
            if self.dan[3][i] is button:
                if self.btn_loadBHC['text'] == 'ПЕРЕЗАГРУЗКА /\nРЕДАКТИРОВАНИЕ БХК':
                    break
                if self.dan[4][i]:
                    self.dan[3][i].config(width=8,font=('Courier',11,'bold'),borderwidth=0,fg='#aa0000',bg='#FFF8B0' )
                    self.dan[0][i].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
                    self.dan[4][i] = False
                else:
                    self.dan[3][i].config(width=8,font=('Courier',11,'bold'),borderwidth=0,fg='#555555',bg='#eeeeee')
                    self.dan[0][i].delete(0,END)
                    self.dan[0][i].insert(0,'0000000000000000')
                    self.dan[0][i].configure(font=('Courier',16),bg='#eeeeee',fg='#666666',state='disabled')
                    self.dan[4][i] = True
    #СБРОС БХК
    def sbrBHC(self):
        for i in range(26):
            self.dan[3][i].config(width=8,font=('Courier',11,'bold'),borderwidth=0,fg='#555555',bg='#eeeeee')
            self.dan[0][i].delete(0,END)
            self.dan[0][i].insert(0,'0000000000000000')
            self.dan[0][i].configure(font=('Courier',16),bg='#eeeeee',fg='#666666',state='disabled')
            self.dan[4][i] = True
    #Активация кн "Сброс БХК" и дезактивация кн "Перезагр/редакт БХК":        
    def vvod_or_perezagr(self):
        if self.btn_loadBHC['text'] == 'ПОДТВЕРЖДЕНИЕ\nВВОДА':
            if self.reg_adr['state'] == 'normal':
                self.adr_vvod = int(self.reg_adr.get(), base=2)
                self.used_reg_adr = 1
                if self.adr_vvod > 25:
                    mb.showwarning('ОШИБКА ВВОДА', 'ЗНАЧЕНИЕ РЕГ.АДР.\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                    return
                else:
                    self.sch_comand["text"] = self.reg_adr.get()
                    self.sch_comand.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7')
                    self.canv.itemconfig(self.rest_reg_adr, outline='#aaaaaa', width=2)#Рамка Рег-А выкл
                    self.canv.itemconfig(self.rest_sch_com, outline='#FF9E30', width=3)#Рамка СчКом
                    self.canv.itemconfig(self.arr_sch_com1, fill='#ED9FB9')#Стрелка изРА в СчК
                    self.canv.itemconfig(self.arr_vvoda_1, fill='#dddddd')#Сброс стрелки ввода в РА
            if self.reg_base['state'] == 'normal':
                self.base_vvod = int(self.reg_base.get(), base=2)
                self.reg_base_on = 1
                self.canv.itemconfig(self.rest_reg_base, outline='#aaaaaa', width=3)#Рамка Рег-Б вкл
                self.canv.itemconfig(self.arr_reg_base1, fill='#dddddd')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base2, fill='#dddddd')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base3, fill='#dddddd')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base4, fill='#dddddd')#Вкл стрелки ввода в РА
            self.read_text()
            self.check = False
            self.btn_run_prog.configure(state=NORMAL)
            if self.check:
                return
            self.sbros_BHC.configure(state=DISABLED)
            self.btn_loadBHC['text'] = 'ПЕРЕЗАГРУЗКА /\nРЕДАКТИРОВАНИЕ БХК'
            self.btn_reg_base.configure(state=DISABLED)
            self.btn_reg_adr.configure(state=DISABLED)
            self.shiny_on()
        else:
            tmp = int(self.reg_base.get(), base=2)
            self.sbros_uualu()
            self.btn_loadBHC['text'] = 'ПОДТВЕРЖДЕНИЕ\nВВОДА'
            self.sbros_BHC.configure(state=NORMAL)
            self.bhk_off_rect_and_triang()
            self.shiny_off()
            for i,command in enumerate(self.program):
                self.dan[0][i].insert(0, command)
                if self.mask_prog[i]:
                    self.dan[0][i].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
                else:
                    self.dan[0][i].configure(font=('Courier',16),bg='#eeeeee',fg='#666666',state='disabled')
            self.program.clear()
            self.mask_prog.clear()
            if tmp != 0:
                self.btn_reg_base['text'] = 'СБРОС\nРег.Базы'
                self.reg_base.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")
                self.reg_base.insert(0, f'{tmp:04b}')
                self.base_vvod = tmp
                self.canv.itemconfig(self.rest_reg_base, outline='#FF9E30', width=3)#Рамка Рег-Б вкл
                self.canv.itemconfig(self.arr_reg_base1, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base2, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base3, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base4, fill='#ED9FB9')#Вкл стрелки ввода в РА
            self.check = True   
    #Активизация всех шин 
    def shiny_on(self):
        for i in range(len(self.shina_upr)):
            self.canv.itemconfig(self.shina_upr[i], fill='#81D885')
        for i in range(len(self.u_)):
            self.canv.itemconfig(self.u_[i], fill='#81D885')
        for i in range(len(self.shina_adr)):
            self.canv.itemconfig(self.shina_adr[i], fill='#ED9FB9')
        for i in range(len(self.adr_)):
            self.canv.itemconfig(self.adr_[i], fill='#ED9FB9')
        for i in range(len(self.shina_dan)):
            self.canv.itemconfig(self.shina_dan[i], fill='#ADADFF')
        for i in range(len(self.dn_)):
            self.canv.itemconfig(self.dn_[i], fill='#ADADFF')
    #Деактивизация всех шин 
    def shiny_off(self):
        for i in range(len(self.shina_upr)):
            self.canv.itemconfig(self.shina_upr[i], fill='#dddddd')
        for i in range(len(self.arr_upr)):
            self.canv.itemconfig(self.arr_upr[i], fill='#dddddd')
        for i in range(len(self.u_)):
            self.canv.itemconfig(self.u_[i], fill='#dddddd')
        for i in range(len(self.shina_adr)):
            self.canv.itemconfig(self.shina_adr[i], fill='#dddddd')
        for i in range(len(self.adr_)):
            self.canv.itemconfig(self.adr_[i], fill='#dddddd')
        for i in range(len(self.shina_dan)):
            self.canv.itemconfig(self.shina_dan[i], fill='#dddddd')
        for i in range(len(self.dn_)):
            self.canv.itemconfig(self.dn_[i], fill='#dddddd')
    #Функция чтения БХК, сохранения в списке(массиве) и валидации введённых данных:
    def read_text(self):
        self.memory.clear()
        self.program.clear()
        self.mask_prog.clear()
        for i in range(26):
            self.memory.append(self.dan[0][i].get())
            self.program.append(self.dan[0][i].get())
            if self.dan[0][i]['fg'] == '#6644ff':
                self.mask_prog.append(1)
            else:
                self.mask_prog.append(0)
    #ФУНКЦИЯ ЗАПРЕЩЕНИЯ ВВОДА НА ПОЛЯ БХК и рег.адр, рег.базы после подтверждения ввода
    def keep_unchanged_entry_or_fill_only_0_1(self,event, on_entry):
        if self.btn_loadBHC['text'] == 'ПЕРЕЗАГРУЗКА /\nРЕДАКТИРОВАНИЕ БХК':
            if on_entry in [self.reg_base, self.reg_adr]:
                tmp = on_entry.get()
                on_entry.insert(0,tmp)
            for i in range(26):
                if self.dan[0][i] is on_entry:
                    self.dan[0][i].insert(0, self.memory[i])
                    break
        if self.btn_loadBHC['text'] == 'ПОДТВЕРЖДЕНИЕ\nВВОДА':
            self.read_text()
            if on_entry in [self.reg_base, self.reg_adr]:
                tmp = on_entry.get()
                if event.char not in "01":
                    on_entry.insert(0,tmp)
                    mb.showwarning('ОШИБКА ВВОДА', 'ДОЛЖНЫ БЫТЬ ВВЕДЕНЫ ДВОИЧНЫЕ ЧИСЛА, "0" ИЛИ "1".')
            for i in range(26):
                if self.dan[0][i] is on_entry:
                    if event.char not in "01":
                        self.dan[0][i].insert(0, self.memory[i])
                        mb.showwarning('ОШИБКА ВВОДА', 'ДОЛЖНЫ БЫТЬ ВВЕДЕНЫ ДВОИЧНЫЕ ЧИСЛА, "0" ИЛИ "1".')
                        break
        if self.ron is on_entry:
            tmp = on_entry.get()
            if event.char not in "01":
                self.ron.insert(0, tmp)
                mb.showwarning('ОШИБКА ВВОДА', 'ДОЛЖНЫ БЫТЬ ВВЕДЕНЫ ДВОИЧНЫЕ ЧИСЛА, "0" ИЛИ "1".')
    def bhk_off_rect_and_triang(self): 
        for i in range(26):
            self.canv.itemconfig(self.dan[2][i], fill='#dddddd',outline='white')
            self.canv.itemconfig(self.dan[1][i], outline='white',width=0)
    #СЧЁТЧИК ЦИКЛОВ С ВЫДЕЛЕНИЕМ СТРОК В БХК И ДЕШИФРАТОРА:
    def canv_itcnfg(self,x):    
        self.bhk_off_rect_and_triang()
        self.canv.itemconfig(self.dan[1][x], outline='#ff8800', width=2)
        self.canv.itemconfig(self.dan[2][x], fill='#ff8800')
    #Функция замены цвета номеров команд 
    def change_color_nb_comm(self, color):
        for text in self.nb_comm:
            self.canv.itemconfig(text, fill=color)
    #Функции для смены режима выполнения программы
    def switch_rezim(self, btn):
        if btn is self.avt_btn:
            self.avt_btn.configure(fg='#26a69a')
            self.tact_btn.configure(bg='#26a69a',fg='white')
            self.cikl_btn.configure(bg='#26a69a',fg='white')
            self.canv.itemconfig(self.avt_rest,outline='#26a69a', width=2)
            self.canv.itemconfig(self.tact_rest,outline='white', width=2)
            self.canv.itemconfig(self.cikl_rest,outline='white', width=2)
            self.btn_run_prog.configure(text='СТАРТ')
        if btn is self.tact_btn:
            self.avt_btn.configure(bg='#26a69a',fg='white')
            self.tact_btn.configure(fg='#26a69a')
            self.cikl_btn.configure(bg='#26a69a',fg='white')
            self.canv.itemconfig(self.avt_rest,outline='white', width=2)
            self.canv.itemconfig(self.tact_rest,outline='#26a69a', width=2)
            self.canv.itemconfig(self.cikl_rest,outline='white', width=2)
            self.btn_run_prog.configure(text= 'ВЫПОЛНИТЬ ТАКТ')
        if btn is self.cikl_btn:
            self.avt_btn.configure(bg='#26a69a',fg='white')
            self.tact_btn.configure(bg='#26a69a',fg='white')
            self.cikl_btn.configure(fg='#26a69a')
            self.canv.itemconfig(self.avt_rest,outline='white', width=2)
            self.canv.itemconfig(self.tact_rest,outline='white', width=2)
            self.canv.itemconfig(self.cikl_rest,outline='#26a69a', width=2)
            self.btn_run_prog.configure(text='ВЫПОЛНИТЬ ЦИКЛ')
            self.shc_tkt.config(text='0000',justify=CENTER,font='Courier 18',bg='#F6F6F6',fg='#666666')
    #СБРОС УУ И АЛУ
    def sbros_uualu(self):
        self.memory = ['' for _ in range(26)] #spicok command
        self.numb_takt = 0  #номер такта
        self.current_comm = '0000000000000000' #текущая ком
        self.sc = 0 #Значение указателя счётчика команд = aадрес ячейки(ССч10)
        self.value_akkum = 0 #Значение акк (ССч10)
        self.value_akkum_base_2 = '0000000000000000' #Значение акк (ССч2)
        self.value_reg1 = 0 #1-ое cлагаемое
        self.value_reg2 = 0 #2-ое cлагаемое
        self.value_flag_int = 0
        self.adr_int = 0 #номер ячейки адреса обработчика прерывани
        self.value_forward = '0000000000000000'     #Значение для пересылки            
        self.addr_forward = '000000'  #Номер ячейки перевода
        self.check = False
        self.r_com.configure(text='0000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
        self.sch_comand.configure(text='000000',font='Courier 18',fg='#666666',bg='#F6F6F6')
        self.reg1.configure(text='00000000000000000',font='Courier 18',fg='#666666',bg='#F6F6F6')
        self.reg2.configure(text='00000000000000000',font='Courier 18',fg='#666666',bg='#F6F6F6')
        self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
        self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.rest_r_com,outline='#aaaaaa',width=2)
        self.r_com.configure(text='0000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
        self.canv.itemconfig(self.lin1, fill='#dddddd')
        self.canv.itemconfig(self.lin1a, fill='#dddddd')
        self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
        self.canv.itemconfig(self.rect23, outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.arr_r_com, fill='#dddddd')
        self.canv.itemconfig(self.arr_vid_adr, fill='#dddddd')
        self.canv.itemconfig(self.arr_com, fill='#dddddd')
        self.canv.itemconfig(self.arr_iz_reg_base, fill='#dddddd')
        self.canv.itemconfig(self.arrow7,fill='#cccccc')
        self.canv.itemconfig(self.arrow8,fill='#ff8800')
        self.canv.itemconfig(self.rect22, fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.txt22, fill='grey')
        self.canv.itemconfig(self.desh_com, fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.txt24, fill='grey')
        self.canv.itemconfig(self.rect23, fill='#f5f5f5',outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.txt23, fill='grey')
        self.canv.itemconfig(self.lin2, fill='#dddddd')
        self.canv.itemconfig(self.lin4, fill='#dddddd')
        self.canv.itemconfig(self.lin5, fill='#dddddd')
        self.canv.itemconfig(self.arr_sch_com4, fill='#dddddd') 
        self.canv.itemconfig(self.arr_lin5, fill='#dddddd')
        self.canv.itemconfig(self.arr_reg1, fill='#dddddd')
        self.canv.itemconfig(self.lin3, fill='#dddddd')
        self.canv.itemconfig(self.lin7, fill='#dddddd')
        self.canv.itemconfig(self.arr_lin6, fill='#dddddd')
        self.canv.itemconfig(self.arr_reg2, fill='#dddddd')
        self.canv.itemconfig(self.arr_reg1_s, fill='#dddddd')
        self.canv.itemconfig(self.arr_reg2_s, fill='#dddddd')
        self.canv.itemconfig(self.summat, fill='#f5f5f5')
        self.canv.itemconfig(self.arr_sumt_akk, fill='#dddddd')
        self.canv.itemconfig(self.arr_akk, fill='#dddddd')
        self.canv.itemconfig(self.arr_ron1, fill='#dddddd')
        self.canv.itemconfig(self.arr_ron2, fill='#dddddd')
        self.canv.itemconfig(self.rest_ron, outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.rest_sch_com, outline='#aaaaaa', width=2)
        self.canv.itemconfig(self.arr_sch_com3, fill='#dddddd')
        self.canv.itemconfig(self.rest_reg1, outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.rest_reg2, outline='#aaaaaa',width=2)
        self.canv.itemconfig(self.arrow9,fill='#dddddd')
        self.canv.itemconfig(self.line_sch_com2, fill='#dddddd')
        self.canv.itemconfig(self.arr_sch_com2, fill='#dddddd')
        self.canv.itemconfig(self.line_ptrenos1, fill='#dddddd')  #Пересылка из Акк в Рег.1
        self.canv.itemconfig(self.line_ptrenos2a, fill='#dddddd') #Пересылка из Акк в Рег.1
        self.canv.itemconfig(self.line_ptrenos3, fill='#dddddd')  #Пересылка из Акк в Рег.1
        self.canv.itemconfig(self.line_ptrenos4, fill='#dddddd')  #Пересылка из Акк в Рег.1
        self.canv.itemconfig(self.line_ptrenos5, fill='#dddddd')  #Пересылка из Акк в Рег.1
        self.canv.itemconfig(self.arr_vvoda_1, fill='#dddddd')    #Сброс стрелки ввода в РА
        self.canv.itemconfig(self.ln_shadr_v_ra, fill='#dddddd')  #Стрелка из ША в РА
        self.canv.itemconfig(self.arr_shadr_v_ra, fill='#dddddd') #Стрелка из ША в РА
        self.canv.itemconfig(self.arr_ra_in_shad, fill='#dddddd') #Стрелка из Р.Адр в ША
        self.canv.itemconfig(self.desh_adr, fill='#f5f5f5')       #Сброс ДША
        self.canv.itemconfig(self.txt_dsha, fill='grey')          #Сброс текст ДША
        self.canv.itemconfig(self.rect_shc_tkt, outline='#aaaaaa', width=2)
        self.canv.itemconfig(self.val_sm_adr, text='')
        self.shc_tkt.config(text='0000',justify=CENTER,font='Courier 18',bg='#F6F6F6',fg='#666666')
        self.btn_run_prog.configure(state=DISABLED)
        self.canv.itemconfig(self.rest_flag_int, outline='#aaaaaa', width=2)#Рамка Рег-Б вкл
        self.canv.itemconfig(self.contr_int, fill='#f5f5f5')
        self.canv.itemconfig(self.txt_contr_int, fill='grey')
        self.canv.itemconfig(self.arr_upr6, fill='#dddddd')
        self.txt_adr_int['text']=''
        self.txt_adr_int['bg'] = '#f5f5f5'
        self.cikl_btn.configure(state="normal")
        self.tact_btn.configure(state="normal")
        self.omega_func(1)             #Сброс признака омега #omega off
        self.sbros_ra()               #Сброс регистра адреса
        self.sbros_rb()                #Сброс регистра базы
        self.sbros_ro()                #Сброс вых.регистра 
        self.bpk1_and_reg2_off()     #Сброс БПК-1 и Рег-2
        self.summ_and_akk_off()      #Сброс сумматора и аккумулятора
        self.arrows_akkum_bpk2_off() #Сброс стрелки из Аккум в БПК-2
        self.bpk2_off()              #Сброс БПК-2
        self.trigzn_and_dsh0_off()   #Сброс триггеров знака и дешифр нулевого рез-та
        self.r_sost_off()            #Сброс регистра состояния
        self.sum_otnos_adr_off()     #Сброс сумматора относитесльного адреса
        self.oper_and_adresat_off()  #Сброс отображения операции и адресации в БУО
        self.off_arrows()
        self.off_arr_deshifr()
        self.change_color_nb_comm('#f5f5f5')
        self.switch_int('1')
    #Возврат в исходное состояние стрелок дешифратора КОП, стрелок и номеров тактов
    def off_arr_deshifr(self):
        for i in range(len(self.arrow_DC)):
           self.canv.itemconfig(self.arrow_DC[i], fill='#dddddd')
    def off_arrows(self):
        for i in range(len(self.arrow_takt)):
            self.canv.itemconfig(self.arrow_takt[i],fill='#cccccc')
        for i in range(len(self.nb_takt)):
            self.canv.itemconfig(self.nb_takt[i],fill='#F5F5F5')
    #Сброс Рег.Адр
    def sbros_ra(self):
        self.adr_vvod = 0
        self.used_reg_adr = 0
        self.canv.itemconfig(self.arr_sch_com1, fill='#dddddd')
        self.canv.itemconfig(self.arr_vvoda_1, fill='#dddddd')
        self.canv.itemconfig(self.rest_reg_adr, outline='#aaaaaa', width=2)#Рамка Рег-А выкл
        self.btn_reg_adr['text'] = 'ВКЛ\nРег.Адреса'
        self.btn_reg_adr.configure(state=NORMAL)
        self.reg_adr.configure(state=NORMAL)
        self.reg_adr.insert(0,'000000')  #Заполнение по умолчанию
        self.reg_adr.configure(font='Courier 18',fg='#666666',bg='#F6F6F6',state="readonly")
    #Сброс Рег.Баз
    def sbros_rb(self):
        self.base_vvod = 0
        self.canv.itemconfig(self.arr_reg_base1, fill='#dddddd')#Вкл стрелки ввода в РА
        self.canv.itemconfig(self.arr_reg_base2, fill='#dddddd')#Вкл стрелки ввода в РА
        self.canv.itemconfig(self.arr_reg_base3, fill='#dddddd')#Вкл стрелки ввода в РА
        self.canv.itemconfig(self.arr_reg_base4, fill='#dddddd')#Вкл стрелки ввода в РА
        self.canv.itemconfig(self.rest_reg_base, outline='#aaaaaa', width=2)#Рамка Рег-А выкл
        self.btn_reg_base['text'] = 'ВКЛ\nРег.Базы'
        self.btn_reg_base.configure(state=NORMAL)
        self.reg_base.configure(state=NORMAL)
        self.reg_base.insert(0,'0000')  #Заполнение по умолчанию   
        self.reg_base.configure(font='Courier 18',fg='#666666',bg='#F6F6F6',state="readonly")
    #Сброс Вых.Рег.
    def sbros_ro(self):
        self.canv.itemconfig(self.rest_ron, outline='#aaaaaa', width=2)#Рамка Вых.Рег. выкл
        self.btn_ron['text'] = 'ВКЛ\nБуф.Рег.'
        self.btn_ron.configure(state=NORMAL)
        self.ron.configure(state=NORMAL)
        self.ron.insert(0,'0000000000000000')  #Заполнение по умолчанию
        self.ron.configure(font='Courier 20',fg='#666666',bg='#F6F6F6',state="readonly")
    ##Смена функций кнопки "Вкл/Сброса Рег.Адреса" "Вкл/Сброса Рег.Базы" "Вкл/Сброса ВыхРег"
    def sbros_or_aktiviz(self, btn):
        if btn is self.btn_reg_adr:
            if self.btn_reg_adr['text'] == 'ВКЛ\nРег.Адреса':
                self.btn_reg_adr['text'] = 'СБРОС\nРег.Адреса'
                self.reg_adr.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")
                self.canv.itemconfig(self.rest_reg_adr, outline='#FF9E30', width=3)#Рамка Рег-А вкл
                self.canv.itemconfig(self.arr_vvoda_1, fill='#ED9FB9')#Вкл стрелки ввода в РА
            else:
                self.sbros_ra()
        elif btn is self.btn_reg_base:
            if self.btn_reg_base['text'] == 'ВКЛ\nРег.Базы':
                self.btn_reg_base['text'] = 'СБРОС\nРег.Базы'
                self.reg_base.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")
                self.canv.itemconfig(self.rest_reg_base, outline='#FF9E30', width=3)#Рамка Рег-Б вкл
                self.canv.itemconfig(self.arr_reg_base1, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base2, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base3, fill='#ED9FB9')#Вкл стрелки ввода в РА
                self.canv.itemconfig(self.arr_reg_base4, fill='#ED9FB9')#Вкл стрелки ввода в РА
            else:
                self.sbros_rb()
        else:
            if self.btn_ron['text'] == 'ВКЛ\nБуф.Рег.':
                self.btn_ron['text'] = 'СБРОС\nБуф.Рег.'
                self.ron.configure(font=('Courier',20,'bold'),fg='#6644ff',bg='#feffbd', state="normal")#Шрифт Вых.Рег
                self.canv.itemconfig(self.rest_ron, outline='#E347FF',width=3)#Рамка
            else:
                self.sbros_ro()
    #Функция ВКЛ вычислителя относительного адреса
    def sum_otnos_adr_on(self):
        self.canv.itemconfig(self.arr_iz_schcom, fill='#ED9FB9')      #Стрелка из Р.Адр в См.Адр
        self.canv.itemconfig(self.ln_iz_shn_adr, fill='#ED9FB9')      #Линия в сумматор адреса из шины адр
        self.canv.itemconfig(self.arr_iz_shn_adr, fill='#ED9FB9')     #Стрелка в сууматор адр из шины адр
        self.canv.itemconfig(self.arr_v_shn_adr1, fill='#ED9FB9')     #Стрелка из сумматора в шину адр 1
        self.canv.itemconfig(self.arr_v_shn_adr2, fill='#ED9FB9')     #Стрелка из сумматора в шину адр
        self.canv.itemconfig(self.summat_adr, fill='#FFD8CC')         #Вкл Сумматора адреса
        self.canv.itemconfig(self.txt_sm_adr, fill='#993333')         #Вкл СмАдр (Текст)
    #Функция ВЫКЛ вычислителя относительного адреса
    def sum_otnos_adr_off(self):
        self.canv.itemconfig(self.arr_iz_schcom, fill='#dddddd')      #Стрелка из Р.Адр в См.Адр
        self.canv.itemconfig(self.ln_iz_shn_adr, fill='#dddddd')      #Линия в сумматор адреса из шины адр
        self.canv.itemconfig(self.arr_iz_shn_adr, fill='#dddddd')     #Стрелка в сууматор адр из шины адр
        self.canv.itemconfig(self.arr_v_shn_adr1, fill='#dddddd')     #Стрелка из сумматора в шину адр 1
        self.canv.itemconfig(self.arr_v_shn_adr2, fill='#dddddd')     #Стрелка из сумматора в шину адр
        self.canv.itemconfig(self.summat_adr, fill='#f5f5f5')         #Выкл Сумматора адреса
        self.canv.itemconfig(self.txt_sm_adr, fill='grey')#Выкл СмАдр (Текст)
    #Функция активиз и заполн-я Рег-1 для логич-го отриц-я
    def reg1_on_for_logicNOT(self):
        self.reg1['text'] = '11111111111111111'
        self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
        self.canv.itemconfig(self.arr_upr1,fill='#81D885')    #Сигн упр Рег-1
        self.canv.itemconfig(self.arr_reg1, fill='#ADADFF')   #Голубой цвет стрелки из БПК-1 в Рег-1
        self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1     
    #Функция активизации БПК-1 и Рег-1:
    def bpk1_and_reg1_on(self):
        self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
        self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
        self.canv.itemconfig(self.arr_upr1,fill='#81D885')            #Сигн упр Рег-1
        self.canv.itemconfig(self.arr_upr1a,fill='#81D885')           #Сигн упр БПК-1
        self.canv.itemconfig(self.arr_BPK1, fill='#ADADFF')           #Голубой цвет стрелки из шины в БПК-1
        self.canv.itemconfig(self.rest_BPK1, fill='#FFDE91')          #Активизация БПК-1(заливка)
        self.canv.itemconfig(self.txt_BPK1, fill='#993333')           #Активизация БПК-1(текст)
        self.canv.itemconfig(self.arr_reg1, fill='#ADADFF')           #Голубой цвет стрелки из БПК-1 в Рег-1
    #Функция выключения БПК-1 и Рег-1:
    def bpk1_and_reg1_off(self):
        self.canv.itemconfig(self.arr_BPK1, fill='#dddddd')           #Выкл стрелки к БПК-1
        self.canv.itemconfig(self.rest_BPK1, fill='#f5f5f5')          #Выкл БПК-1(заливка)
        self.canv.itemconfig(self.txt_BPK1, fill='grey')              #Выкл БПК-1(текст)
        self.canv.itemconfig(self.arr_reg1, fill='#dddddd')           #Выкл стрелки из БПК-1 в Рег-2
        self.canv.itemconfig(self.arr_upr1a,fill='#dddddd')           #Выкл сигн упр БПК-1
        self.canv.itemconfig(self.arr_upr1,fill='#dddddd')            #Сигн упр Рег-2
    #Функция активизации БПК-1 и Рег-2:
    def bpk1_and_reg2_on(self):
        self.reg2.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-2
        self.canv.itemconfig(self.arr_reg2, fill='#ADADFF')           #Голубой цвет стрелки из БПК-1 в Рег-2
        self.canv.itemconfig(self.rest_reg2, outline='#E347FF',width=3)#Выделение рамки Рег-2
        self.canv.itemconfig(self.arr_upr1a,fill='#81D885')           #Сигн упр БПК-1
        self.canv.itemconfig(self.arr_upr2,fill='#81D885')            #Сигн упр Рег-2
        self.canv.itemconfig(self.txt_BPK1, fill='#993333')           #Активизация БПК-1(текст)
        self.canv.itemconfig(self.arr_BPK1, fill='#ADADFF')           #Голубой цвет стрелки из шины в БПК-1
        self.canv.itemconfig(self.rest_BPK1, fill='#FFDE91')          #Активизация БПК-1(заливка)
    #Функция выключения БПК-1 и Рег-2:
    def bpk1_and_reg2_off(self):
        self.canv.itemconfig(self.arr_BPK1, fill='#dddddd')           #Выкл стрелки к БПК-1
        self.canv.itemconfig(self.rest_BPK1, fill='#f5f5f5')          #Выкл БПК-1(заливка)
        self.canv.itemconfig(self.txt_BPK1, fill='grey')              #Выкл БПК-1(текст)
        self.canv.itemconfig(self.arr_reg2, fill='#dddddd')           #Выкл стрелки из БПК-1 в Рег-2
        self.canv.itemconfig(self.arr_upr1a,fill='#dddddd')           #Выкл сигн упр БПК-1
        self.canv.itemconfig(self.arr_upr2,fill='#dddddd')            #Сигн упр Рег-2
    #Функция активизации сумматора и аккумулятора:
    def summ_and_akk_on(self):
        self.akkum.configure(font=('Courier',20,'bold'),fg='#6644ff',bg='#feffbd')#Активизация аккумулятора
        self.canv.itemconfig(self.rest_akkum, outline='#E347FF',width=3)#Активизация аккумулятора(рамка)
        self.canv.itemconfig(self.arr_upr3,fill='#81D885')            #Сигн упр сумматором
        self.canv.itemconfig(self.arr_upr4,fill='#81D885')            #Сигн упр аккум
        self.canv.itemconfig(self.arr_reg1_s, fill='#ADADFF')         #Активизация стрелки из Рег-1 в сумматор
        self.canv.itemconfig(self.arr_reg2_s, fill='#ADADFF')         #Активизация стрелки из Рег-2 в сумматор
        self.canv.itemconfig(self.summat, fill='#FFDE91')             #Активизация сумматора(заливка)
        self.canv.itemconfig(self.txt_sumt, fill='#993333')           #Активизация сумматора(текст)
        self.canv.itemconfig(self.arr_sumt_akk, fill='#ADADFF')       #Активизация стрелки из сумматора в аккумулятор
    #Выкл сумматора и аккумулятора:
    def summ_and_akk_off(self):
        self.canv.itemconfig(self.arr_reg1_s, fill='#dddddd')         #Выкл стрелки из Рег.1
        self.canv.itemconfig(self.arr_reg2_s, fill='#dddddd')         #Выкл стрелки из Рег.2
        self.reg1.configure(text='00000000000000000',font='Courier 18',fg='#666666',bg='#F6F6F6')#Выкл Рег.1(поле)
        self.canv.itemconfig(self.rest_reg1, outline='#aaaaaa',width=2)#Выкл Рег.1(рамка)
        self.reg2.configure(text='00000000000000000',font='Courier 18',fg='#666666',bg='#F6F6F6')#Выкл Рег.2(поле)
        self.canv.itemconfig(self.rest_reg2, outline='#aaaaaa',width=2)#Выкл Рег.2(рамка)
        self.canv.itemconfig(self.summat, fill='#f5f5f5')             #Выкл Сумматора(заливка)
        self.canv.itemconfig(self.txt_sumt, fill='grey')              #Выкл сумматора(текст)
        self.canv.itemconfig(self.arr_sumt_akk, fill='#dddddd')       #Выкл стрелки из сумматора в Аккумулятор
        self.canv.itemconfig(self.arr_upr3,fill='#dddddd')            #Выкл сигн упр сумматором
        self.canv.itemconfig(self.arr_upr4,fill='#dddddd')            #Выкл сигн упр аккум
    #Омега_Функции
    def omega_func(self,rezim):
        if rezim == 1: #omega off
            self.omega.configure(fg='#aaaaaa')
            for i in range(len(self.omega_)):
               self.canv.itemconfig(self.omega_[i], fill='#dddddd')
        elif rezim == 2: #omega red
            self.omega.configure(fg='#ff0000')
            for i in range(len(self.omega_)):
               self.canv.itemconfig(self.omega_[i], fill='#ff0000')
        elif rezim == 3: #omega blue
            self.omega.configure(fg='#5555ff')
            for i in range(len(self.omega_)):
                self.canv.itemconfig(self.omega_[i], fill='#5555ff')
    #Функция активизации триггера знака и сумматора по модулю-2:
    def trigzn_and_smod2_on(self):
        self.canv.itemconfig(self.rest_trig, fill='#FFDE91')          #Активизация Тр.Зн
        self.canv.itemconfig(self.txt_trig1, fill='#993333')          #Активизация Тр.Зн(текст)
        self.canv.itemconfig(self.krug_trig, outline='#993333')       #Активизация сумматора по мод-2
        self.canv.itemconfig(self.line_in_krug1, fill='#993333')      #Активизация сумматора по мод-2
        self.canv.itemconfig(self.line_in_krug2, fill='#993333')      #Активизация сумматора по мод-2
     #Функция активизации дешифратора нулевого результата и регистра состояния:
    def dsh0_and_regsost_on(self):
        self.canv.itemconfig(self.ln_trig_out, fill='#E347FF')        #Активизация Сигнала из Тр.Зн
        self.canv.itemconfig(self.arr_trig_out, fill='#E347FF')       #Активизация Сигнала из Тр.Зн
        self.canv.itemconfig(self.dsh_nul, fill='#FFDE91')            #Активизация Дш."0"
        self.canv.itemconfig(self.txt_dsh_nul, fill='#993333')        #Активизация Дш."0"(текст)
        self.canv.itemconfig(self.ln_dsh_in1, fill='#E347FF')         #Активизация стрелки в Дш."0"
        self.canv.itemconfig(self.ln_dsh_in2, fill='#E347FF')         #Активизация стрелки в Дш."0"
        self.canv.itemconfig(self.arr_dsh_in, fill='#E347FF')         #Активизация стрелки в Дш."0"
        self.canv.itemconfig(self.ln_dsh_out1, fill='#E347FF')        #Активизация стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.ln_dsh_out2, fill='#E347FF')        #Активизация стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.arr_dsh_out, fill='#E347FF')       #Активизация стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.ln_akkum_out1, fill='#E347FF')       #Активизация стрелки из Дш."0" в Рег.Сост
        self.r_sost.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег.С (поле)
        self.canv.itemconfig(self.rest_r_sost, outline='#E347FF',width=3)#Активизация Рег.С(рамка)
    #Функция выключения триггера знака, сумматора по модулю-2 и дешифратора нулевого результата:
    def trigzn_and_dsh0_off(self):
        self.canv.itemconfig(self.rest_trig, fill='#f5f5f5')          #Выкл Тр.Зн(заливка)
        self.canv.itemconfig(self.txt_trig1, fill='grey')             #Выкл Тр.Зн(текст)
        self.canv.itemconfig(self.krug_trig, outline='#aaaaaa')       #Выкл сумматора по мод-2
        self.canv.itemconfig(self.line_in_krug1, fill='#aaaaaa')      #Выкл сумматора по мод-2
        self.canv.itemconfig(self.line_in_krug2, fill='#aaaaaa')      #Выкл сумматора по мод-2
        self.canv.itemconfig(self.ln_trig_out, fill='#dddddd')        #Выкл Сигнала из Тр.Зн
        self.canv.itemconfig(self.arr_trig_out, fill='#dddddd')       #Выкл Сигнала из Тр.Зн
        self.canv.itemconfig(self.dsh_nul, fill='#f5f5f5')            #Выкл Дш."0"
        self.canv.itemconfig(self.txt_dsh_nul, fill='grey')           #Выкл Дш."0"(текст)
        self.canv.itemconfig(self.ln_dsh_in1, fill='#dddddd')         #Выкл стрелки в Дш."0"
        self.canv.itemconfig(self.ln_dsh_in2, fill='#dddddd')         #Выкл стрелки в Дш."0"
        self.canv.itemconfig(self.arr_dsh_in, fill='#dddddd')         #Выкл стрелки в Дш."0"
        self.canv.itemconfig(self.ln_dsh_out1, fill='#dddddd')        #Выкл стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.ln_dsh_out2, fill='#dddddd')        #Выкл стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.arr_dsh_out, fill='#dddddd')        #Выкл стрелки из Дш."0" в Рег.Сост
        self.canv.itemconfig(self.ln_akkum_out1, fill='#dddddd')        
    #Функция выключения Рег.Сост:
    def r_sost_off(self):
        self.r_sost.configure(font='Courier 18',text='0000',fg='#666666',bg='#F6F6F6')#Выкл Рег.С (рамка)
        self.canv.itemconfig(self.rest_r_sost, outline='#aaaaaa',width=2)#Выкл Рег.С(поле)
        self.canv.itemconfig(self.ln_r_sost, fill='#dddddd')          #Сигнал из Рег.Сост
        self.canv.itemconfig(self.arr_r_sost, fill='#dddddd')         #Сигнал из Рег.Сост
        self.canv.itemconfig(self.arr_sost, fill='#dddddd')           #Сигнал в УУ из Рег.Сост
    #Сигнал из Рег.С. в УУ
    def sign_rsost_in_uu(self):
        self.canv.itemconfig( self.ln_r_sost, fill='#E347FF')          #Сигнал из Рег.Сост
        self.canv.itemconfig( self.arr_r_sost, fill='#E347FF')         #Сигнал из Рег.Сост
        self.canv.itemconfig( self.arr_sost, fill='#E347FF')          #Сигнал в УУ из Рег.Сост ln_r_sost
    #Отображение переполнения разрядной сетки:
    def perepoln_fix(self):
        self.r_sost['text'] = '1000'                             #Установка значения Рег.Сост. при переполнении.
        self.r_sost.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#fffde7')#Активизация Рег.С (поле)
        self.canv.itemconfig(self.rest_r_sost, outline='#E347FF',width=3)#Активизация Рег.С(рамка)
        self.canv.itemconfig(self.ln_trig_out, fill='#E347FF')        #Активизация Сигнала из Тр.Зн
        self.canv.itemconfig(self.arr_trig_out, fill='#E347FF')       #Активизация Сигнала из Тр.Зн
        self.canv.itemconfig(self.ln_r_sost, fill='#E347FF')          #Сигнал из Рег.Сост
        self.canv.itemconfig(self.arr_r_sost, fill='#E347FF')         #Сигнал из Рег.Сост
        self.canv.itemconfig(self.arr_sost, fill='#E347FF')           #Сигнал в УУ из Рег.Сост
        mb.showerror('ОШИБКА', 'ПЕРЕПОЛНЕНИЕ РАЗРЯДНОЙ СЕТКИ!')
    #Запись в регистр сосотояния:
    def write_in_r_sost(self):
        if self.value_akkum > 0:                       #Условие для установки знач Рег.Сост. при полож-ом рез-те.
            self.r_sost['text'] = '0010'             #Установка значения Рег.Сост. при положительном результате.
        elif self.value_akkum < 0:                       #Условие для установки знач Рег.Сост. при отриц-м рез-те.
            self.r_sost['text'] = '0100'             #Установка знач Рег.Сост. при отриц-рез-те.
        else:                                           #Условие для установки знач Рег.Сост. при нулевом рез-те.
            self.r_sost['text'] = '0001'            #Установка значения Рег.Сост. при нулевом результате.
    #Функция активизации БПК-2:
    def bpk2_on(self):
        self.canv.itemconfig(self.arr_akk, fill='#ADADFF')            #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.ln_akkum_out1, fill='#ADADFF')      #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.line_ptrenos2b, fill='#ADADFF')     #Стрелка в БПК-2
        self.canv.itemconfig(self.line_ptrenos1, fill='#ADADFF')      #Жирная линия из аккумулятора
        self.canv.itemconfig(self.arr_upr4a,fill='#81D885')           #Сигн упр БПК-2
        self.canv.itemconfig(self.arr_upr4b,fill='#81D885')           #Сигн упр БПК-2
        self.canv.itemconfig(self.rest_BPK2, fill='#FFDE91')          #Активизация БПК-1(заливка)
        self.canv.itemconfig(self.txt_BPK2, fill='#993333')           #Активизация БПК-1(текст)
    #Функция активизации стрелки из АКК в РЕГ-1:
    def arrow_akk_to_reg1_on(self):
        self.canv.itemconfig(self.line_ptrenos1, fill='#ADADFF')            #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.ln_akkum_out1, fill='#ADADFF')      #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.line_ptrenos2a, fill='#ADADFF')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos3, fill='#ADADFF')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos4, fill='#ADADFF')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos5, fill='#ADADFF')      #Стрелка из Аккуммулятора в рег1
    #Функция дезактивизации стрелки из АКК в РЕГ-1:
    def arrow_akk_to_reg1_off(self):
        self.canv.itemconfig(self.line_ptrenos1, fill='#dddddd')            #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.ln_akkum_out1, fill='#dddddd')      #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.line_ptrenos2a, fill='#dddddd')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos3, fill='#dddddd')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos4, fill='#dddddd')      #Стрелка из Аккуммулятора в рег1
        self.canv.itemconfig(self.line_ptrenos5, fill='#dddddd')      #Стрелка из Аккуммулятора в рег1
    #Функция выключения стрелок из аккумулятора в БПК-2:
    def arrows_akkum_bpk2_off(self):
        self.canv.itemconfig(self.arr_akk, fill='#dddddd')            #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.ln_akkum_out1, fill='#dddddd')      #Стрелка из Аккуммулятора
        self.canv.itemconfig(self.line_ptrenos2b, fill='#dddddd')     #Стрелка в БПК-2
        self.canv.itemconfig(self.line_ptrenos1, fill='#dddddd')      #Жирная линия из аккумулятора
    #Функция выключения БПК-2:
    def bpk2_off(self):
        self.canv.itemconfig(self.arr_BPK2, fill='#dddddd')           #Стрелка с БПК-2 в шину
        self.canv.itemconfig(self.arr_upr4a,fill='#dddddd')           #Сигн упр БПК-2
        self.canv.itemconfig(self.arr_upr4b,fill='#dddddd')           #Сигн упр БПК-2
        self.canv.itemconfig(self.rest_BPK2, fill='#f5f5f5')          #Выкл БПК-2(заливка)
        self.canv.itemconfig(self.txt_BPK2, fill='grey')              #Выкл БПК-2(текст)
    #Отображение операции и вида адресации при двухадресном сложении, вычитании, лог. И, лог. ИЛИ, "МОД2"
    def com_2_addr(self, operator):
        if self.current_comm[5:8] == '001':
            if operator == '00011':
                self.lb_oper.config(text='Операция:  Д1 + Д2')
            elif operator == '00100':
                self.lb_oper.config(text='Операция:  Д1 - Д2')
            elif operator == '01011':
                self.lb_oper.config(text='Операция:  Д1 & Д2')
            elif operator == '01100':
                self.lb_oper.config(text='Операция:  Д1 v Д2')
            elif operator == '01101':
                self.lb_oper.config(text='Операция:  Д1 mod2 Д2')
            self.lb_adresat.config(text='Адресация: Д')
        elif  self.current_comm[5:8] == '010':
            if operator == '00011':
                self.lb_oper.config(text='Операция:  (А1) + (А2)')
            elif operator == '00100':
                self.lb_oper.config(text='Операция:  (А1) - (А2)')
            elif operator == '01011':
                self.lb_oper.config(text='Операция:  (А1) & (А2)')
            elif operator == '01100':
                self.lb_oper.config(text='Операция:  (А1) v (А2)')
            elif operator == '01101':
                self.lb_oper.config(text='Операция:  (А1) mod2 (А2)')
            self.lb_adresat.config(text='Адресация: (А) = Д')
        elif  self.current_comm[5:8] == '011':
            if operator == '00011':
                self.lb_oper.config(text='Операция:  (А1) + (А2)')
            elif operator == '00100':
                self.lb_oper.config(text='Операция:  (А1) - (А2)')
            elif operator == '01011':
                self.lb_oper.config(text='Операция:  (А1) & (А2)')
            elif operator == '01100':
                self.lb_oper.config(text='Операция:  (А1) v (А2)')
            elif operator == '01101':
                self.lb_oper.config(text='Операция:  (А1) mod2 (А2)')
            self.lb_adresat.config(text='Адресация: (Ак)=А; (А)=Д')
        else:
            if operator == '00011':
                 self.lb_oper.config(text='Операция:  (А1) + (А2)')
            elif operator == '00100':
                self.lb_oper.config(text='Операция:  (А1) - (А2)')
            elif operator == '01011':
                self.lb_oper.config(text='Операция:  (А1) & (А2)')
            elif operator == '01100':
                self.lb_oper.config(text='Операция:  (А1) v (А2)')
            elif operator == '01101':
                self.lb_oper.config(text='Операция:  (А1) mod2 (А2)')
            self.lb_adresat.config(text='Адресация: А=Б+С; (А)=Д')
    #Сброс отображения операции и адресации
    def oper_and_adresat_off(self):
        self.lb_oper.config(text='',bg='#F6F6F6')
        self.lb_adresat.config(text='',bg='#F6F6F6')
    #Функция преобразрвания base2 -> base10:
    def trans_base2_to_base10(self, tmp):
        if tmp[0] == '0':
            return int(tmp, base=2)
        else:
            return -int(tmp[1:], base=2)
    #Функция преобразрвания в ПК:
    def trans_to_DIR(self, tmp):
        if tmp >= 0:
            return f'{tmp:016b}'
        else:
            return '1' + f'{-tmp:015b}'
    #Функция преобразрвания в МДК
    def trans_to_MDK(self, tmp1, tmp2):
        if tmp1 >= 0:
            tmp1 = f'{tmp1:017b}'
            tmp1 = list(tmp1)
            tmp1[0:2] = '00'
            if self.value_akkum >= 32768:
                tmp1[0:2] = '01'    
            tmp1 = ''.join(tmp1)
            tmp2['text'] = tmp1
        else:
            mask = (1 << 17) - 1
            tmp1 = ((abs(tmp1) ^ mask) + 1)
            tmp1 = list(f'{tmp1:017b}')
            tmp1[0:2] = '11'
            if self.value_akkum <= -32768:
                tmp1[0:2] = '10'
            tmp1 = ''.join(tmp1)
            tmp2['text'] = tmp1
    # Функции обработки сумматора
    def sum_processing(self, COP):
        if COP[0:5] in ['00011', '00001']:
            self.value_akkum = self.value_reg1 + self.value_reg2
        if COP[0:5] in ['00100', '00010']:
            self.value_akkum = self.value_reg1 - self.value_reg2
        if COP[0:5] == '01010':
            self.value_akkum = ~self.value_reg2
        if COP[0:5] == '01011':
            self.value_akkum = self.value_reg1 & self.value_reg2
        if COP[0:5] == '01100':
            self.value_akkum = self.value_reg1 | self.value_reg2
        if COP[0:5] == '01101':
            self.value_akkum = self.value_reg1 ^ self.value_reg2
        self.trans_to_MDK(self.value_akkum, self.akkum)
        self.canv.itemconfig(self.arr_ra_in_shad, fill='#dddddd') #Стрелка из Р.Адр в ША
        self.summ_and_akk_on()                               #Активизация сумматора и аккумулятора
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.bpk1_and_reg1_off()
            self.bpk1_and_reg2_off()                         #Выключение БПК-1, Рег-1 и Рег-2
            self.trigzn_and_smod2_on()               #Активизация ТрЗн и Сумматора по мод-2
        if abs(self.value_akkum) >= 32768:
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.omega_func(2)      #red                       #Выделение символа "омега"
            self.perepoln_fix()                          #Функция переполнения
        else:
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.omega_func(3)      #blue                      #Выделение символа "омега"
    #ОБШИЙ СБРОС
    def obs_sbr(self):
        self.bhk_off_rect_and_triang()
        self.sbrBHC()
        self.sbros_BHC.configure(state=NORMAL)
        self.btn_loadBHC.configure(text='ПОДТВЕРЖДЕНИЕ\nВВОДА')
        self.sbros_uualu()
        self.shiny_off()
    #Функции для смены прерывания
    def switch_int(self, flag):
        if flag == '0':
            self.value_flag_int = 1
            self.canv.itemconfig(self.rest_flag_int, outline='#FF9E30', fill='#fffde7', width=3)#Рамка Рег-Б вкл
            self.canv.itemconfig(self.txt_flag_int , fill='#993333', text='1')
            self.canv.itemconfig(self.contr_int, fill='#FFD8CC')
            self.txt_adr_int.configure(bg='#FFD8CC')
            self.canv.itemconfig(self.txt_contr_int , fill='#993333')
            self.btn_int1['state'] = 'normal'
            self.btn_int2['state'] = 'normal'
            self.btn_int3['state'] = 'normal'
        if flag == '1':
            self.value_flag_int = 0
            self.btn_int1.configure(bg='#26a69a', fg='white')
            self.btn_int2.configure(bg='#26a69a', fg='white')
            self.btn_int3.configure(bg='#26a69a', fg='white')
            self.canv.itemconfig(self.rest_flag_int, outline='#aaaaaa', fill='#f5f5f5', width=2)#Рамка ТрПр выкл
            self.canv.itemconfig(self.txt_flag_int , fill='#666666', text='0')
            self.canv.itemconfig(self.contr_int, fill='#f5f5f5')
            self.txt_adr_int.configure(bg='#f5f5f5', text='')
            self.canv.itemconfig(self.txt_contr_int, fill='grey')
            self.canv.itemconfig(self.arr_upr6, fill='#dddddd')
            self.canv.itemconfig(self.lb_req_int, fill='#666666')
            self.canv.itemconfig(self.ln_control_int, fill='#dddddd')
            self.canv.itemconfig(self.arr_control_int, fill='#dddddd')
            self.canv.itemconfig(self.arr_int_rect23, fill='#dddddd')
            self.canv.itemconfig(self.triang_int1, fill='#dddddd')
            self.canv.itemconfig(self.triang_int2, fill='#dddddd')
            self.canv.itemconfig(self.triang_int3, fill='#dddddd')
            self.canv.itemconfig(self.rest_int3,outline='white', width=2)
            self.canv.itemconfig(self.rest_int2,outline='white', width=2)
            self.canv.itemconfig(self.rest_int1,outline='white', width=2)
            self.btn_int1['state'] = 'disabled'
            self.btn_int2['state'] = 'disabled'
            self.btn_int3['state'] = 'disabled'
    # #Функии выполнения прер.
    def click_int(self, btn):
        self.canv.itemconfig(self.arr_control_int, fill='#f72bb6')
        self.canv.itemconfig(self.ln_control_int, fill='#f72bb6')
        self.canv.itemconfig(self.arr_int_rect23, fill='#f72bb6')
        self.canv.itemconfig(self.arr_upr6, fill='#ff8800')
        self.canv.itemconfig(self.lb_req_int, fill='#ff8800')
        self.txt_adr_int['bg'] = '#FFD8CC'
        if btn is self.btn_int1:
            self.canv.itemconfig(self.triang_int1, fill='#ff8800')
            self.canv.itemconfig(self.triang_int2, fill='#dddddd')
            self.canv.itemconfig(self.triang_int3, fill='#dddddd')
            self.btn_int3.configure(bg='#26a69a',fg='white')
            self.btn_int2.configure(bg='#26a69a',fg='white')
            self.btn_int1.configure(bg='white', fg='#26a69a')
            self.canv.itemconfig(self.rest_int3,outline='white', width=2)
            self.canv.itemconfig(self.rest_int2,outline='white', width=2)
            self.canv.itemconfig(self.rest_int1,outline='#26a69a', width=2)
            self.txt_adr_int['text']='Адрес: 001110'
            self.adr_int = 14
        elif btn is self.btn_int2:
            self.canv.itemconfig(self.triang_int2, fill='#ff8800')
            self.canv.itemconfig(self.triang_int1, fill='#dddddd')
            self.canv.itemconfig(self.triang_int3, fill='#dddddd')
            self.btn_int3.configure(bg='#26a69a',fg='white')
            self.btn_int1.configure(bg='#26a69a',fg='white')
            self.btn_int2.configure(fg='#26a69a', bg='white')
            self.canv.itemconfig(self.rest_int3,outline='white', width=2)
            self.canv.itemconfig(self.rest_int1,outline='white', width=2)
            self.canv.itemconfig(self.rest_int2,outline='#26a69a', width=2)
            self.txt_adr_int['text']='Адрес: 010001'
            self.adr_int = 17
        elif btn is self.btn_int3:
            self.canv.itemconfig(self.triang_int3, fill='#ff8800')
            self.canv.itemconfig(self.triang_int2, fill='#dddddd')
            self.canv.itemconfig(self.triang_int1, fill='#dddddd')
            self.btn_int2.configure(bg='#26a69a',fg='white')
            self.btn_int1.configure(bg='#26a69a',fg='white')
            self.btn_int3.configure(fg='#26a69a', bg='white')
            self.canv.itemconfig(self.rest_int2,outline='white', width=2)
            self.canv.itemconfig(self.rest_int1,outline='white', width=2)
            self.canv.itemconfig(self.rest_int3,outline='#26a69a', width=2)
            self.txt_adr_int['text']='Адрес: 010100'
            self.adr_int = 20
    #ШАГИ КОМАНДЫ
    def step1(self):
        if self.adr_int != 0:
            self.value_save_sc = self.sc
            self.value_save_reg_state = self.r_sost['text']
            self.value_save_akk = self.value_akkum
            self.canv.itemconfig(self.rest_flag_int, outline='#e0c08a', fill='#f5f4e6', width=3) #Дезактивизация триггера прерывания
            self.canv.itemconfig(self.txt_flag_int , fill='#b8a0a9', text='1')                   #Дезактивизация триггера прерывания
            self.btn_int1['state'] = 'disabled'
            self.btn_int2['state'] = 'disabled'
            self.btn_int3['state'] = 'disabled'
            self.sc = self.adr_int
            self.adr_int = 0
            if self.current_comm[0:5] in ['00001', '00010', '00011', '00100', '01010', '01011', '01100', '01101']:
                self.check_signal = 1
        elif self.used_reg_adr != 0:
            self.sc = self.adr_vvod
            self.used_reg_adr = 0
        if self.current_comm[0:5] == '10000':
            self.sc = int(self.sch_comand['text'], 2)
        self.canv_itcnfg(self.sc)
        self.current_comm=self.memory[self.sc]
        self.r_com['text'] = self.current_comm
        self.r_com.configure(font=('Courier',20,'bold'), fg='#6644ff', bg='#feffbd')
        self.sch_comand['text'] = f'{self.sc:06b}'
        self.sch_comand.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#feffbd')
        self.canv.itemconfig(self.rect22, fill='#FFD8CC')
        self.canv.itemconfig(self.txt22, fill='#993333')
        self.canv.itemconfig(self.desh_com, fill='#FFD8CC')
        self.canv.itemconfig(self.txt24, fill='#993333')
        self.canv.itemconfig(self.rect23, fill='#FFD8CC')     #Активизация Блока микроопераций(заливка)
        self.canv.itemconfig(self.txt23, fill='#993333')      #Активизация блока микроопераций(текст)
        self.canv.itemconfig(self.desh_adr, fill='#FFD8CC')   #Активизация ДША
        self.canv.itemconfig(self.txt_dsha, fill='#993333')   #Активизация ДША
        self.lb_oper.config(text='',bg='#FFD8CC')
        self.lb_adresat.config(text='',bg='#FFD8CC')
        self.canv.itemconfig(self.rest_r_com, outline='#FF476C',width=3)
        self.canv.itemconfig(self.arr_r_com, fill='#dddddd')
        self.canv.itemconfig(self.lin1, fill='#dddddd')
        self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
        self.canv.itemconfig(self.arr_com, fill='#ADADFF')
        self.canv.itemconfig(self.rest_sch_com, outline='#ff9e30', width=3)
        self.canv.itemconfig(self.arrow8, fill='#cccccc')
        self.canv.itemconfig(self.arrow1, fill='#ff8800')     #Стрелка деш тактов
        self.canv.itemconfig(self.num_1, fill='#993333')      #Номер такта on
        self.canv.itemconfig(self.num_2, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_3, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_4, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_5, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_6, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_7, fill='#FFD8CC')      #Номер такта off
        self.canv.itemconfig(self.num_8, fill='#FFD8CC')      #Номер такта off
        self.change_color_nb_comm('#FFD8CC')
        self.canv.itemconfig(self.arr_sch_com1, fill='#dddddd')#Стрелка из рег Адр в Сч ком
        self.canv.itemconfig(self.arr_sch_com3, fill='#ff8800')#Стрелка из Сч ком в Шину Адр
        self.canv.itemconfig(self.arrow9, fill='#ff8800')
        self.reg_adr.insert(0,'000000')  #Заполнение по умолчанию
        self.reg_adr.configure(font='Courier 18',fg='#666666',bg='#F6F6F6')
        self.trigzn_and_dsh0_off()#Выкл ТрЗн и Дш"0"
        self.off_arr_deshifr()
        self.omega_func(1)
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)   
    def step2(self):
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            if self.current_comm[0:5] in self.LST_OPER:
                self.canv.itemconfig(self.arr_r_com, fill='#91E3A6')      #
                self.canv.itemconfig(self.lin1, fill='#91E3A6')
                self.canv.itemconfig(self.arr_vid_adr, fill='#91E3A6')    #
                self.canv.itemconfig(self.lin1a, fill='#91E3A6')
                self.canv.itemconfig(self.arr_rect23, fill='#91E3A6')
                self.canv.itemconfig(self.rest_sch_com, outline='#FF9E30', width=3)
            
        if self.current_comm[0:5] not in self.LST_OPER:
            self.btn_run_prog.configure(state=DISABLED)
            mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!\nКОП НЕ СУЩЕСТВУЕТ!')
            if self.btn_run_prog['text'] == 'СТАРТ':
                self.check = True
            return
        elif self.current_comm[0:5] == self.LST_OPER[14]:
            if self.current_comm[5:] != '00000000000':
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            else:
                self.btn_run_prog.configure(state=DISABLED)
                self.lb_oper.config(text='Операция:  Останов')
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.canv.itemconfig(self.arrowDC_15, fill='#91E3A6')
                    self.canv.itemconfig(self.comm_15, fill='#993333')
                    self.canv.itemconfig(self.arrow1, fill='#cccccc')             #Предыдущая стрелка Деш тактов
                    self.canv.itemconfig(self.arrow2, fill='#ff8800')             #Очередная стрелка деш тактов
                    self.canv.itemconfig(self.num_1, fill='#FFD8CC')              #Номер такта off
                    self.canv.itemconfig(self.num_2, fill='#993333')              #Номер такта on
                    self.canv.itemconfig(self.arr_com, fill='#dddddd')
                    self.canv.itemconfig(self.arr_r_com, fill='#91E3A6')      #
                    self.canv.itemconfig(self.lin1, fill='#91E3A6')
                    self.canv.itemconfig(self.arr_vid_adr, fill='#91E3A6')    #
                    self.canv.itemconfig(self.lin1a, fill='#91E3A6')
                    self.canv.itemconfig(self.arr_rect23, fill='#91E3A6')
                    self.canv.itemconfig(self.rest_sch_com, outline='#FF9E30', width=3)
                    self.canv.itemconfig(self.arr_sch_com3, fill='#dddddd')
                    self.canv.itemconfig(self.rest_sch_com, outline='#aaaaaa', width=2)
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                mb.showinfo('ВНИМАНИЕ', 'ВЫПОЛНЕНИЕ ПРОГРАММЫ ЗАВЕРШЕНО!')
                self.cikl_btn.configure(state="normal")
                self.tact_btn.configure(state="normal")
                self.btn_run_prog.configure(state="normal") 
                return
        elif self.current_comm == '0000000000000000':
            self.btn_run_prog.configure(state=DISABLED)
            self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
            mb.showerror('ОШИБКА', 'ПУСТАЯ ЯЧЕЙКА ПАМЯТИ!')
            if self.btn_run_prog['text'] == 'СТАРТ':
                self.check = True
            return
        else:
            if self.current_comm[0:5] != '10000':
                self.sc = self.sc+1
                self.sch_comand['text'] = f'{self.sc:06b}'
            else:
                tmp = self.dan_entry[24].get()
                self.sch_comand['text']= tmp[2:8]
                tmp = '00000000' + tmp[8:]
                self.dan_entry[24].insert(0, tmp)
        
        if self.current_comm[0:5] == '00001':   #'00001' - Сложение с содерж АКК ОДНОАДР КОМ 
            self.canv.itemconfig(self.arrowDC_1, fill='#91E3A6')
            self.canv.itemconfig(self.comm_1, fill='#993333')
            if self.current_comm[5:8] == '001':
                self.lb_oper.config(text='Операция:  (Рег-1) + Д')
                self.lb_adresat.config(text='Адресация: Д')
            elif self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  (Рег-1) + (А)')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '00010':   #'00010' - Вычитанние из содерж АКК ОДНОАДР КОМ
            self.canv.itemconfig(self.arrowDC_2, fill='#91E3A6')
            self.canv.itemconfig(self.comm_2, fill='#993333')
            if self.current_comm[5:8] == '001':
                self.lb_oper.config(text='Операция:  (Рег-1) - Д')
                self.lb_adresat.config(text='Адресация: Д')
            elif self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  (Рег-1) - Д')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '00011':   #'00011' - Сложение ДВУХАДР КОМ
            self.canv.itemconfig(self.arrowDC_3, fill='#91E3A6')
            self.canv.itemconfig(self.comm_3, fill='#993333')
            self.com_2_addr(self.current_comm[0:5])
            
        if self.current_comm[0:5] == '00100':   #'00100' - Вычитание ДВУХАДР КОМ
            self.canv.itemconfig(self.arrowDC_4, fill='#91E3A6')
            self.canv.itemconfig(self.comm_4, fill='#993333')
            self.com_2_addr(self.current_comm[0:5])
            
        if self.current_comm[0:5] == '00101':   #'00101' - Пересылка из ЯП в Вых.Рег.
            self.canv.itemconfig(self.arrowDC_5, fill='#91E3A6')
            self.canv.itemconfig(self.comm_5, fill='#993333')
            if self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  (А) -> Вых.Рег')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')  
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True   
                return
            
        if self.current_comm[0:5] == '00110':                          #'00110' - Пересылка из ЯП в РЕГ-1 !!
            self.canv.itemconfig(self.arrowDC_6, fill='#91E3A6')
            self.canv.itemconfig(self.comm_6, fill='#993333')
            if self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  (А) -> Рег-1')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '00111':                          #'00111' - Пересылка из АККУМУЛЯТОРА в ЯП
            self.canv.itemconfig(self.arrowDC_7, fill='#91E3A6')
            self.canv.itemconfig(self.comm_7, fill='#993333')
            if self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  (Акк) -> А')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '01000':                          #'01000' - Безусловный переход
            self.sch_comand['text'] = '000000'
            self.canv.itemconfig(self.arrowDC_8, fill='#91E3A6')
            self.canv.itemconfig(self.comm_8, fill='#993333')
            self.canv.itemconfig(self.line_sch_com2, fill='#91E3A6')
            self.canv.itemconfig(self.arr_sch_com2, fill='#91E3A6')
            self.canv.itemconfig(self.rest_sch_com, outline='#aaaaaa', width=2)
            self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
            if self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  БУП -> А')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '01001':                          #'01001' - Условный переход
            self.canv.itemconfig(self.arrowDC_9, fill='#91E3A6')
            self.canv.itemconfig(self.comm_9, fill='#993333')
            if self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  УП -> А')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            if self.value_akkum < 0:
                self.sch_comand['text'] = '000000'
            self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
            self.canv.itemconfig(self.line_sch_com2, fill='#91E3A6')
            self.canv.itemconfig(self.arr_sch_com2, fill='#91E3A6')
            
        if self.current_comm[0:5] == '01010':                          #'01010' - отрицание
            self.canv.itemconfig(self.arrowDC_10, fill='#91E3A6')
            self.canv.itemconfig(self.comm_10, fill='#993333')
            if self.current_comm[5:8] == '001':
                self.lb_oper.config(text='Операция:  not Д')
                self.lb_adresat.config(text='Адресация: Д')
            elif self.current_comm[5:8] == '010':
                self.lb_oper.config(text='Операция:  not (А)')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНЫЙ ВИД АДРЕСАЦИИ!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '01011':                          #'01011' - логическое "И"
            self.canv.itemconfig(self.arrowDC_11, fill='#91E3A6')
            self.canv.itemconfig(self.comm_11, fill='#993333')
            self.com_2_addr(self.current_comm[0:5])
            
        if self.current_comm[0:5] == '01100':                          #'01100' - логическое "ИЛИ"
            self.canv.itemconfig(self.arrowDC_12, fill='#91E3A6')
            self.canv.itemconfig(self.comm_12, fill='#993333')
            self.com_2_addr(self.current_comm[0:5])
            
        if self.current_comm[0:5] == '01101':                          #'01101' - сложение по модулю-2
            self.canv.itemconfig(self.arrowDC_13, fill='#91E3A6')
            self.canv.itemconfig(self.comm_13, fill='#993333')
            self.com_2_addr(self.current_comm[0:5])
            
        if self.current_comm[0:5] == '01110':                          #'01110' - Пересыл из Аккумулятора в Вых.Рег
            if self.current_comm[5:] != '00000000000':
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            else:
                self.canv.itemconfig(self.arrowDC_14, fill='#91E3A6')
                self.canv.itemconfig(self.comm_14, fill='#993333')
                self.lb_oper.config(text='Операция:  (Акк) -> Вых.Рег')
                
        if self.current_comm[0:5] == '10000':                          #'10000' - IRET
            if self.current_comm[5:] != '00000000000':
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            else:
                self.canv.itemconfig(self.arrowDC_16, fill='#91E3A6')
                self.canv.itemconfig(self.comm_16, fill='#993333')
                self.lb_oper.config(text='Операция:(А24) -> PC, Рег.С')
                self.lb_adresat.config(text='               (A25) -> (Акк)')
        if self.current_comm[0:5] == '10001':                          #'10001' - хранение состояния
            if self.current_comm[5:] != '00000000000':
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            else:
                tmp = '00' + f'{self.value_save_sc:06b}' + '00000000'
                self.dan_entry[24].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
                self.dan_entry[24].insert(0,tmp)
                self.canv.itemconfig(self.arrowDC_17, fill='#91E3A6')
                self.canv.itemconfig(self.comm_17, fill='#993333')
                self.lb_oper.config(text='Операция:PC, Рег.С -> (A24)')
                self.lb_adresat.config(text='               (Акк) -> (A25)')
        
        if self.current_comm[0:5] == '10010':                      #'10010' - Пересыл из вых.рег. в ЯП
            if self.current_comm[5:8] == '010':
                self.canv.itemconfig(self.arrowDC_18, fill='#91E3A6')
                self.canv.itemconfig(self.comm_18, fill='#993333')
                self.lb_oper.config(text='Операция: Вых.Рег -> (A)')
                self.lb_adresat.config(text='Адресация: (А) = Д')
            else:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            
        if self.current_comm[0:5] == '10011':
            if self.current_comm[5:] != '00000000000':
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'НЕВЕРНАЯ КОМАНДА!')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            else:
                self.canv.itemconfig(self.arrowDC_19, fill='#91E3A6')
                self.canv.itemconfig(self.comm_19, fill='#993333')
                self.lb_oper.config(text='Операция:  (Акк) -> (Рег-1)')
            
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['100']:#СЛОЖ,ВЫЧ,И,ИЛИ,МОД-2 (ОТН адр) ДВУХАДР
            self.reg_adr.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")#Активизация РА
            if self.base_vvod == 0:
                tmp = f'{(self.sc-1):06b}'                           #Текущее значение СчКом
            else:
                tmp = f'{self.base_vvod:06b}'
            self.reg_adr.insert(0, tmp)                        #Запись в РА текущего значения СчКом
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_reg_adr, outline='#FF9E30', width=3)#Рамка Рег-А вкл
                self.canv.itemconfig(self.ln_shadr_v_ra, fill='#ED9FB9')  #Стрелка из ША в РА
                self.canv.itemconfig(self.arr_shadr_v_ra, fill='#ED9FB9') #Стрелка из ША в РА
                if self.base_vvod != 0:
                    self.canv.itemconfig(self.arr_iz_reg_base, fill='#ED9FB9')
                    
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.arrow1, fill='#cccccc')             #Предыдущая стрелка Деш тактов
            self.canv.itemconfig(self.arrow2, fill='#ff8800')             #Очередная стрелка деш тактов
            self.canv.itemconfig(self.num_1, fill='#FFD8CC')              #Номер такта off
            self.canv.itemconfig(self.num_2, fill='#993333')              #Номер такта on
            self.canv.itemconfig(self.arr_com, fill='#dddddd')
        self.canv.itemconfig(self.rect23, outline='#8AD48E',width=3)  #Блок микроопераций
        self.canv.itemconfig(self.arr_sch_com3, fill='#dddddd')
        if self.current_comm[0:5] not in ['01001', '10001']:
            self.r_sost_off()
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    def step3(self):
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001']:    #СЛОЖ,ВЫЧИТ,ОТРИЦ (ЯП) с (РЕГ-1)(непоср адр), преобразование в МДК (ОДНОАДР КОМ) с полем вида адресации
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin2, fill='#ADADFF')
                self.canv.itemconfig(self.lin3, fill='#ADADFF')
                self.canv.itemconfig(self.lin4, fill='#ADADFF')
                self.canv.itemconfig(self.lin5, fill='#ADADFF')
                self.canv.itemconfig(self.arr_lin5, fill='#ADADFF')
            
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['010']:    #СЛОЖЕН,ВЫЧИТ, ОТРИЦАНИЕ (ЯП) с (РЕГ-1) (прямая адр) ОДНОАДР КОМ с полем вида адресации
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin2, fill='#ED9FB9')
                self.canv.itemconfig(self.lin3, fill='#ED9FB9')           #Выборка из ЯП 2-го операнда (стрелка адреса из рег.ком)
                self.canv.itemconfig(self.lin4, fill='#ED9FB9')
                self.canv.itemconfig(self.lin5, fill='#ED9FB9')
                self.canv.itemconfig(self.arr_lin5, fill='#ED9FB9')
            if int(self.current_comm[8:], base=2) > 25:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
    
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] == '001':    #СЛОЖЕН, ВЫЧИТ, логич "И","ИЛИ", +МОД-2  (НЕПОСРЕДСТВ АДР) ДВУХАДР
            self.value_reg1=int(self.current_comm[8:12], base=2)
            self.reg1['text'] = f'{self.value_reg1:017b}'
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin2, fill='#ADADFF')
                self.canv.itemconfig(self.lin4, fill='#ADADFF')
                self.canv.itemconfig(self.lin5, fill='#ADADFF')
                self.canv.itemconfig(self.arr_lin5, fill='#ADADFF')
                self.bpk1_and_reg1_on()                                  #Активизация БПК-1 и Рег-1
    
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010', '011', '100'] :#СЛОЖЕН или ВЫЧИТ или "И","ИЛИ","МОД-2" (ПРЯ, КОСВ, ОТН) ДВУХАДР 
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin2, fill='#ED9FB9')               #Выборка операнда из А1 
                self.canv.itemconfig(self.lin4, fill='#ED9FB9')
                self.canv.itemconfig(self.lin5, fill='#ED9FB9')
                self.canv.itemconfig(self.arr_lin5, fill='#ED9FB9')           #Стрелка А1
            if self.current_comm[5:8] == '010':
                if int(self.current_comm[8:12], base=2) > 25:
                    self.btn_run_prog.configure(state=DISABLED)
                    mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                    if self.btn_run_prog['text'] == 'СТАРТ':
                        self.check = True
                    return
            if self.current_comm[5:8] == '011':
                kosv_1 = self.memory[int(self.current_comm[8:12], base=2)]                       #Считывание адреса
                if int(kosv_1,2) > 25:
                    mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС 1-го ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                    if self.btn_run_prog['text'] == 'СТАРТ':
                        self.check = True
                        return
                self.reg_adr.configure(state="normal")
                self.reg_adr.insert(0, kosv_1[10:])                          #Запись в регистр адреса косьвенного адреса
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.reg_adr.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")#Активизация РА
                    self.canv.itemconfig(self.rest_reg_adr, outline='#FF9E30', width=3)#Рамка Рег-А вкл
                    self.canv.itemconfig(self.ln_shadr_v_ra, fill='#ED9FB9')      #Стрелка из ША в РА
                    self.canv.itemconfig(self.arr_shadr_v_ra, fill='#ED9FB9')     #Стрелка из ША в РА
            if self.current_comm[5:8] == '100':
                offset1 = int(self.current_comm[8:12], base=2)
                if self.base_vvod == 0:   
                    otnosit_a = self.sc - 1 + offset1
                else:
                    otnosit_a = self.base_vvod + offset1
                if otnosit_a > 25:
                    mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС 1-го ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                    if self.btn_run_prog['text'] == 'СТАРТ':
                        self.check = True
                        return
                self.value_reg1 = self.trans_base2_to_base10(self.memory[otnosit_a])
                self.canv.itemconfig(self.val_sm_adr, text=f'{otnosit_a:06b}', fill='red')
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.canv.itemconfig(self.ln_shadr_v_ra, fill='#dddddd')      #Стрелка из ША в РА
                    self.canv.itemconfig(self.arr_shadr_v_ra, fill='#dddddd')     #Стрелка из ША в РА
                    self.sum_otnos_adr_on()
        
        if self.current_comm[0:5] in ['00101', '00110', '00111', '10010']    : #ИЗ ЯП В АКК или ИЗ АКК В ЯП или из ЯП в ВЫхРег или из вых.рег. в ЯП
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin2, fill='#ED9FB9')               #Выборка операнда из А1
                self.canv.itemconfig(self.lin3, fill='#ED9FB9')               #Выборка операнда из А2
                self.canv.itemconfig(self.lin4, fill='#ED9FB9')
                self.canv.itemconfig(self.lin5, fill='#ED9FB9')
                self.canv.itemconfig(self.arr_lin5, fill='#ED9FB9')
            if int(self.current_comm[8:], base=2) > 25:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
                
        if self.current_comm[0:8] == '01000010' or self.current_comm[0:8] == '01001010': #БЕЗУСЛ ПЕРЕХ или УСЛ ПЕРЕХ (прямая адр)
            if self.current_comm[0:5] == '01000' or (self.current_comm[0:5] == '01001' and self.value_akkum < 0):
                if int(self.current_comm[8:], base=2) > 25:
                    self.btn_run_prog.configure(state=DISABLED)
                    mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                    if self.btn_run_prog['text'] == 'СТАРТ':
                        self.check = True
                    return
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                if self.current_comm[0:5] == '01000' or (self.current_comm[0:5] == '01001' and self.value_akkum < 0):
                    self.canv.itemconfig(self.lin2, fill='#ED9FB9')               #Выборка из ЯП 1-го операнда
                    self.canv.itemconfig(self.lin3, fill='#ED9FB9')    
                    self.canv.itemconfig(self.lin4, fill='#ED9FB9')
                    self.canv.itemconfig(self.lin5, fill='#ED9FB9')
                    self.canv.itemconfig(self.arr_sch_com4, fill='#ED9FB9')
                self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')#Сброс Аккумулятора
                self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)#Сброс Аккумулятора
                self.r_sost_off()

        if self.current_comm[0:8] == '01110000':                          #'01011' - Пересыл из Аккумулятора в РОН
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':    
                self.bpk2_on()                                   #Активизация БПК-2
            
        if self.current_comm[0:8] == '01111000':    # '01111' - Остан
            pass
        
        if self.current_comm[0:5] == '10000':                              #'10000' - IRET
            tmp = self.dan_entry[24].get()
            self.r_sost['text'] = tmp[12:]
            self.dan_entry[24].insert(0, '0000000000000000')
            if self.check_signal == 1:
                self.sign_rsost_in_uu()
                self.r_sost.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег.С (поле)
                self.canv.itemconfig(self.rest_r_sost, outline='#E347FF',width=3)#Активизация Рег.С(рамка)
        
        if self.current_comm == '1000100000000000':                                   #'10001' - хранение состояния
            self.dan_entry[24]['state'] = 'normal'
            tmp = self.dan_entry[24].get()[0:8] + '0000' + self.value_save_reg_state
            self.dan_entry[24].insert(0, tmp)
            self.r_sost_off()
                
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':    
                self.canv.itemconfig(self.arr_upr4,fill='#81D885')                                   
                
        self.canv.itemconfig(self.arr_iz_reg_base, fill='#dddddd')
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':  
            self.canv.itemconfig(self.arrow2,fill='#cccccc')
            self.canv.itemconfig(self.arrow3,fill='#ff8800')
            self.canv.itemconfig(self.num_2, fill='#FFD8CC')          #Номер такта off
            self.canv.itemconfig(self.num_3, fill='#993333')          #Номер такта on
            self.canv.itemconfig(self.rest_sch_com, outline='#aaaaaa', width=2) 
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    def step4(self):   
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001']:    #СЛОЖ,ВЫЧИТ,ОТРИЦ (ЯП) с (РЕГ-1)(непоср адр), преобразование в МДК (ОДНОАДР КОМ) с полем вида адресации
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bpk1_and_reg2_on()                          #Активизация БПК-1 и Рег-2
                self.canv.itemconfig(self.lin2, fill='#dddddd')          #Первый операнд из РегКом
                self.canv.itemconfig(self.lin3, fill='#dddddd')          #Второй операнд из РегКом
                self.canv.itemconfig(self.lin7, fill='#dddddd')           #Второй операнд из РегКом           
                self.canv.itemconfig(self.arr_lin6, fill='#dddddd')          #Второй операнд из РегКом
            self.value_reg2=int(self.current_comm[8:], base=2)
            if self.current_comm[0:5] == '00001':
                self.trans_to_MDK(self.value_reg2, self.reg2)
                self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
                self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
            if self.current_comm[0:5] == '00010':
                self.trans_to_MDK(-self.value_reg2, self.reg2)
                self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
                self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
            if self.current_comm[0:5] == '01010':
                self.trans_to_MDK(self.value_reg2, self.reg2)
                self.reg1_on_for_logicNOT()
                
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['010']:    #СЛОЖЕНИЕ или ВЫЧИТ или ОТРИЦ (ЯП) с (РЕГ-1)(прямая адр), преобразование в МДК (ОДНОАДР КОМ) с полем вида адресации
            self.value_reg2 = self.trans_base2_to_base10(self.memory[int(self.current_comm[8:], base=2)])
            if self.current_comm[0:5] == '00001':
                self.trans_to_MDK(self.value_reg2, self.reg2)
                self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
                self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
            elif self.current_comm[0:5] == '00010':
                self.trans_to_MDK(-self.value_reg2, self.reg2)
                self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
                self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
            elif self.current_comm[0:5] == '01010':
                self.trans_to_MDK(self.value_reg2, self.reg2)
                self.reg1_on_for_logicNOT()
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin3, fill='#dddddd')       #Выборка из ЯП 2-го операнда (стрелка адреса из рег.ком)
                self.canv.itemconfig(self.lin7, fill='#dddddd')       #Выборка из ЯП 2-го операнда (стрелка адреса из рег.ком)
                self.canv.itemconfig(self.arr_lin6, fill='#dddddd')   #Выборка из ЯП 2-го операнда (стрелка адреса из рег.ком)
                self.bpk1_and_reg2_on()                          #Активизация БПК-1 и Рег-2
                
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['001']:   #СЛОЖЕН,ВЫЧИТ,логич "И","ИЛИ",+МОД-2 (непоср адр) ДВУХАДР    
            self.value_reg2 = int(self.current_comm[12:], base=2)
            if self.current_comm[0:5] == '00100':
                self.trans_to_MDK(-self.value_reg2, self.reg2)
            else:            
                self.trans_to_MDK(self.value_reg2, self.reg2)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bpk1_and_reg2_on()                          #Активизация БПК-1 и Рег-2
                self.canv.itemconfig(self.lin2, fill='#dddddd')
                self.canv.itemconfig(self.lin4, fill='#dddddd')
                self.canv.itemconfig(self.lin5, fill='#dddddd')
                self.canv.itemconfig(self.arr_lin5, fill='#dddddd')
                self.canv.itemconfig(self.lin3, fill='#ADADFF')
                self.canv.itemconfig(self.lin7, fill='#ADADFF')
                self.canv.itemconfig(self.arr_lin6, fill='#ADADFF')
           
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010']:    #СЛОЖЕНИЕ, ВЫЧИТАНИЕ, И,ИЛИ,МОД-2 (ПРЯМАЯ АДР) ДВУХАДР
            self.value_reg1 = self.trans_base2_to_base10(self.memory[int(self.current_comm[8:12], base=2)])       #Считывание адреса 1-го операнда
            self.trans_to_MDK(self.value_reg1, self.reg1)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bpk1_and_reg1_on()                  #Активация и запись в Рег-1

        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['011']:    #СЛОЖЕНИЕ или ВЫЧИТАНИЕ или И,ИЛИ,МОД-2 (КОСВЕННАЯ АДР) ДВУХАДР
            self.value_reg1 = self.trans_base2_to_base10(self.memory[int(self.reg_adr.get(),2)]) 
            self.trans_to_MDK(self.value_reg1, self.reg1)
            if self.btn_run_prog['text'] == 'ВЫПОЛНИТЬ ЦИКЛ':
                self.reg_adr.insert(0, '000000')
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.ln_shadr_v_ra, fill='#dddddd')  #Стрелка из ША в РА
                self.canv.itemconfig(self.arr_shadr_v_ra, fill='#dddddd') #Стрелка из ША в РА
                self.canv.itemconfig(self.arr_ra_in_shad, fill='#ED9FB9') #Стрелка из Р.Адр в ША
                self.bpk1_and_reg1_on()                  #Активация и запись в Рег-1
           
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['100']:#СЛОЖЕН или ВЫЧИТ или И,ИЛИ,МОД-2  (ОТНОСИТ адр) ДВУХАДР
            self.trans_to_MDK(self.value_reg1, self.reg1)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_reg_adr, outline='#aaaaaa', width=2)
                self.sum_otnos_adr_off()
                self.bpk1_and_reg1_on()

        if self.current_comm[0:8] == '00101010':    #ПЕРЕСЫЛКА ИЗ ЯП В ВЫХ.РЕГ. (прямая адр)
            self.value_forward = self.memory[int(self.current_comm[8:], base=2)]
            self.ron.configure(font=('Courier',20,'bold'),fg='#6644ff',bg='#feffbd', state="normal")
            self.ron.insert(0, self.value_forward)
            self.canv.itemconfig(self.rest_ron, outline='#E347FF',width=3)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.arr_ron2, fill='#ADADFF') #Стрелка в Вых.Рег.
                self.canv.itemconfig(self.arr_upr5,fill='#81D885')#Включение упр сигнала к Вых.Рег.

        if self.current_comm[0:8] == '00110010':    #ПЕРЕСЫЛКА ИЗ ЯП В РЕГ1 (прямая адр)
            self.value_forward = self.memory[int(self.current_comm[8:], base=2)] #Считывание адреса операнда
            self.value_reg1 = self.trans_base2_to_base10(self.value_forward)
            self.trans_to_MDK(self.value_reg1, self.reg1)
            self.bpk1_and_reg1_on()          #Активация и запись в Рег-1
        
        if self.current_comm[0:8] == '00111010':    #СОХРАНЕНИЕ В ЯП (ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА) прямая адр
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bpk2_on()                   #Активизация БПК-2
            
        if self.current_comm[0:8] == '01000010':    #БЕЗУСЛОВНЫЙ ПЕРЕХОД 
            self.addr_forward = self.current_comm[10:]
            self.sch_comand['text'] = self.current_comm[10:]#Формирование значения счётчика команд
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_sch_com, outline='#FF9E30',  width=3)#Выделение рамки счётчика команд

        if self.current_comm[0:8] == '01001010':    #УСЛОВНЫЙ ПЕРЕХОД 
            if self.value_akkum <= 0:
                self.addr_forward = self.current_comm[10:]
                self.sch_comand['text'] = self.current_comm[10:]
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.canv.itemconfig(self.rest_sch_com, outline='#FF9E30',  width=3)#Выделение рамки счётчика команд
        
        if self.current_comm[0:8] == '01110000':                          #'1011' - ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ВЫХ.РЕГ
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.arrows_akkum_bpk2_off()                     #Выключение стрелок из аккумулятора в БПК-2
                self.canv.itemconfig(self.arr_BPK2, fill='#ADADFF')   #Стрелка из БПК-2 в шину
       
        if self.current_comm[0:8] == '01111000':    #Остан
            pass
        
        if self.current_comm[0:5] == '10000':                     #IRET
            self.value_akkum = self.trans_base2_to_base10(self.dan_entry[25].get())
            self.dan_entry[25].insert(0, '0000000000000000')
            self.trans_to_MDK(self.value_akkum, self.akkum)
            if self.check_signal == 1:
                self.akkum.configure(font=('Courier',20,'bold'),fg='#6644ff',bg='#feffbd')#Активизация аккумулятора
                self.canv.itemconfig(self.rest_akkum, outline='#E347FF',width=3)#Активизация аккумулятора(рамка)
                self.check_signal = 0
            
        if self.current_comm == '1000100000000000':                        #сохранение состояния
            self.dan_entry[25].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
            self.dan_entry[25].insert(0,self.trans_to_DIR(self.value_save_akk)) 
            self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
            self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)
        
        if self.current_comm[0:5] == '10010':                                 #пересыл из вых.рег. в ЯП
            tmp = int(self.current_comm[8:], base=2)
            self.dan[0][tmp].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
            self.dan[0][tmp].insert(0,self.ron.get())
            self.memory[tmp] = self.ron.get()
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.arr_ron1, fill='#ADADFF')
        
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            self.reg1.configure(font=('Courier',18,'bold'),fg='#6644ff',bg='#feffbd')#Активизация Рег-1
            self.canv.itemconfig(self.rest_reg1, outline='#E347FF',width=3)#Выделение рамки Рег-1
            self.value_reg1 = self.value_akkum
            self.value_akkum = 0
            self.reg1['text'] = f'{self.value_reg1:017b}'
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':    
                self.arrow_akk_to_reg1_on()
                self.canv.itemconfig(self.arr_upr4,fill='#dddddd')
                self.canv.itemconfig(self.arr_upr1,fill='#81D885')            #Сигн упр Рег-1
          
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.lin2, fill='#dddddd')           #Выборка операнда из А1
            if self.current_comm[0:8] not in ['00100001', '00011001', '01011001', '01100001', '01101001'] :
                self.canv.itemconfig(self.lin3, fill='#dddddd')           #Выборка операнда из А2
            self.canv.itemconfig(self.lin4, fill='#dddddd')
            self.canv.itemconfig(self.lin5, fill='#dddddd')
            self.canv.itemconfig(self.arr_sch_com4, fill='#dddddd')
            self.canv.itemconfig(self.arr_lin5, fill='#dddddd')
            self.canv.itemconfig(self.arrow3,fill='#cccccc')
            self.canv.itemconfig(self.arrow4,fill='#ff8800')
            self.canv.itemconfig(self.num_3, fill='#FFD8CC')          #Номер такта off
            self.canv.itemconfig(self.num_4, fill='#993333')
            self.canv.itemconfig(self.val_sm_adr, text='', fill='grey') 
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    def step5(self):
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001', '010']:    #СЛОЖЕН, ВЫЧИТ, ОТРИЦАНИЕ (ЯП)+(РЕГ-1)(непоср, прям адр) ОДНОАДР КОМ с полем вида адресации
            self.sum_processing(self.current_comm[0:8])

        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['001']:   #СЛОЖЕН,ВЫЧИТ,логич "И","ИЛИ",+МОД-2 (непоср адр) ДВУХАДР
            self.sum_processing(self.current_comm[0:8])
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin3, fill='#dddddd')       #Второй операнд из РегКом
                self.canv.itemconfig(self.arr_lin6, fill='#dddddd')   #Второй операнд из РегКом
                self.canv.itemconfig(self.lin7, fill='#dddddd')       #Второй операнд из РегКом
                
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010', '011', '100']: #СЛОЖЕН или ВЫЧИТ,И,ИЛИ,МОД-2 (ПРЯМАЯ, КОСВ или ОТНОС АДР) ДВУХАДР
            self.bpk1_and_reg1_off()
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.lin3, fill='#ED9FB9')  #Выборка из ЯП 2-го операнда
                self.canv.itemconfig(self.lin7, fill='#ED9FB9')
                self.canv.itemconfig(self.arr_lin6, fill='#ED9FB9')
                self.canv.itemconfig(self.arr_reg1, fill='#dddddd')
                self.canv.itemconfig(self.arr_upr1a,fill='#dddddd')#Выкл сигн упр БПК-1
                self.canv.itemconfig(self.arr_upr1,fill='#dddddd')#Выкл сигн упр Рег-1
                
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['011']:#СЛОЖЕН,ВЫЧИТ,И,ИЛИ,МОД-2 (КОСВ АДР) ДВУХАДР
            kosv_2 = self.memory[int(self.current_comm[12:], base=2)]#Считывание адреса
            if int(kosv_2,2) > 25:
                mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС 1-го ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                    return
            self.reg_adr.configure(state="normal")
            self.reg_adr.insert(0, kosv_2[10:])#Запись в регистр адреса косьвенного адреса
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.reg_adr.configure(font=('Courier',18,'bold'), fg='#aa0000', bg='#fffde7',state="normal")#Активизация РА
                self.canv.itemconfig(self.ln_shadr_v_ra, fill='#ED9FB9')#Стрелка из ША в РА
                self.canv.itemconfig(self.arr_shadr_v_ra, fill='#ED9FB9')#Стрелка из ША в РА
                self.canv.itemconfig(self.arr_ra_in_shad, fill='#dddddd')#Стрелка из Р.Адр в ША
                
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] == '100': #СЛОЖЕН или ВЫЧИТ,И,ИЛИ,МОД-2 (ОТНОС АДР) ДВУХАДР
            offset2 = int(self.current_comm[12:], base=2)
            if self.base_vvod == 0:   
                otnosit_b = self.sc - 1 + offset2
            else:
                otnosit_b = self.base_vvod + offset2
            if otnosit_b > 25:
                self.btn_run_prog.configure(state=DISABLED)
                mb.showerror('ОШИБКА', 'ИСПОЛНИТЕЛЬНЫЙ АДРЕС 1-го ОПЕРАНДА\nПРЕВЫШАЕТ ДОПУСТИМОЕ ЗНАЧЕНИЕ')
                if self.btn_run_prog['text'] == 'СТАРТ':
                    self.check = True
                return
            self.value_reg2 = self.trans_base2_to_base10(self.memory[otnosit_b])
            self.canv.itemconfig(self.val_sm_adr, text=f'{otnosit_b:06b}', fill='red')
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_reg_adr, outline='#ff8800', width=3)
                self.canv.itemconfig(self.ln_shadr_v_ra, fill='#dddddd')      #Стрелка из ША в РА
                self.canv.itemconfig(self.arr_shadr_v_ra, fill='#dddddd')     #Стрелка из ША в РА
                self.sum_otnos_adr_on()
                
        if self.current_comm[0:8] == '00101010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В ВЫХ.РЕГ.
            self.canv.itemconfig(self.arr_ron2, fill='#dddddd') #Стрелка в Вых.Рег.
            self.canv.itemconfig(self.arr_upr5,fill='#dddddd')#Включение упр сигнала к Вых.Рег.

        if self.current_comm[0:8] == '00110010':  #ПЕРЕСЫЛКА ИЗ ЯП В Рег-1 (прямая адр)
            self.bpk1_and_reg1_off()
            
        if self.current_comm[0:8] == '00111010':    #ПЕРЕСЫЛ ИЗ Аккумулятора В ЯП (прямая адр)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.arrows_akkum_bpk2_off()#Выкл стрелок из аккумулятора в БПК-2
                self.canv.itemconfig(self.arr_BPK2, fill='#ADADFF')#Стрелка из БПК-2 в шину
            tmp = int(self.current_comm[8:], base=2)
            self.dan[0][tmp].configure(font=('Courier',16,'bold'),fg='#6644ff',bg='white',state='normal',selectbackground='red')
            self.dan[0][tmp].insert(0,self.trans_to_DIR(self.value_akkum))
            self.memory[tmp] = self.trans_to_DIR(self.value_akkum)
         
        if self.current_comm[0:8] == '01000010' or self.current_comm[0:8] == '01001010':    #БЕЗУСЛОВНЫЙ или УСЛОВНЫЙ ПЕРЕХОД (прямая адр)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_sch_com, outline='#aaaaaa', width=2)
                
        if self.current_comm[0:8] == '01110000':            #ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ВЫХОДНОЙ РЕГИСТР (прямая адр)
            self.ron.configure(font=('Courier',20,'bold'),fg='#6644ff',bg='#feffbd', state="normal")#Шрифт Вых.Рег
            self.ron.insert(0, self.trans_to_DIR(self.value_akkum))#Заполнение поля Вых.Рег
            self.canv.itemconfig(self.rest_ron, outline='#E347FF',width=3)#Рамка
            self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
            self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)
            self.value_akkum = 0
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bpk2_off()#Выключение БПК-2
                self.canv.itemconfig(self.arr_ron2, fill='#ADADFF') #Стрелка в Вых.Рег
                self.canv.itemconfig(self.arr_upr5,fill='#81D885')#Упр сигнал к Вых.Рег.
                    
        if self.current_comm[0:8] == '01111000':    #Остан
            pass
        
        if self.current_comm[0:8] == '10000000':    #IRET
            pass
        
        if self.current_comm[0:8] == '10001000':    #сохранение состояния
            pass
        
        if self.current_comm[0:5] == '10010':       #пересыл из вых.рег. в ЯП
            self.ron.configure(font='Courier 20',fg='#666666',bg='#F6F6F6',bd=0)
            self.ron.insert(0,'0000000000000000')#Заполнение по умолчанию
            self.ron.configure(state="readonly")
            self.canv.itemconfig(self.rest_ron, outline='#aaaaaa',width=2)      
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.arr_ron1, fill='#dddddd')
        
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':    
                self.arrow_akk_to_reg1_off()
                self.canv.itemconfig(self.arr_upr1,fill='#dddddd')            #Сигн упр Рег-1
                self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
                self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)
                
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.arrow4,fill='#cccccc')
            self.canv.itemconfig(self.arrow5,fill='#ff8800')
            self.canv.itemconfig(self.num_4, fill='#FFD8CC')  #Номер такта off
            self.canv.itemconfig(self.num_5, fill='#993333')  #Номер такта on
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    def step6(self):
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001', '010']:  #СЛОЖ,ВЫЧИТ (ЯП) с (РЕГ1), ОТРИЦ (НЕПОСР И ПРЯМАЯ АДР) ОДНОАДРЕСНАЯ КОМ с полем вида адресации
            self.summ_and_akk_off()                  #Выкл сумматора и аккумулятора
            self.dsh0_and_regsost_on()               #Активизация Дш"0" и Рег.Сост
            self.write_in_r_sost()                   #Запись в регистр состояния
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                 self.omega_func(1)
                 self.sign_rsost_in_uu()                  #Сигнал из Рег.Сост в УУ
            
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['001']:    #СЛОЖЕНИЕ ВЫЧИТАНИЕ, лог."И",лог."ИЛИ",слож.МОД-2 (НЕПОСРЕДСТВЕННАЯ АДР) ДВУХАДР
            self.summ_and_akk_off()                  #Выкл сумматора и аккумулятора
            self.dsh0_and_regsost_on()               #Активизация Дш"0" и РегСост.
            self.write_in_r_sost()                   #Запись в регистр состояния
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                 self.omega_func(1)

        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010', '011', '100']:    #СЛОЖЕНИЕ, ВЫЧИТАНИЕ, И, ИЛИ, МОД-2 (ПРЯМАЯ, КОСВ, ОТН АДР) ДВУХАДР
            if self.current_comm[5:8] == '010':
                self.value_reg2 = self.trans_base2_to_base10(self.memory[int(self.current_comm[12:], base=2)])
            if self.current_comm[5:8] == '011':
                self.value_reg2 = self.trans_base2_to_base10(self.memory[int(self.reg_adr.get(),2)])
                if self.btn_run_prog['text'] == 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.reg_adr.insert(0, '000000')
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.canv.itemconfig(self.ln_shadr_v_ra, fill='#dddddd')  #Стрелка из ША в РА
                    self.canv.itemconfig(self.arr_shadr_v_ra, fill='#dddddd') #Стрелка из ША в РА
                    self.canv.itemconfig(self.arr_ra_in_shad, fill='#ED9FB9') #Стрелка из Р.Адр в ША
            if self.current_comm[5:8] == '100':
                self.canv.itemconfig(self.rest_reg_adr, outline='#aaaaaa', width=2)
                self.sum_otnos_adr_off()
            if self.current_comm[0:5] == '00100':
                self.trans_to_MDK(-self.value_reg2, self.reg2)
            else:
                self.trans_to_MDK(self.value_reg2, self.reg2)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.arr_upr1a,fill='#B4D9B6')   #Сигн упр БПК-1
                self.canv.itemconfig(self.arr_BPK1, fill='#ADADFF')   #Голубой цвет стрелки из шины в БПК-1
                self.canv.itemconfig(self.rest_BPK1, fill='#FFDE91')  #Активизация БПК-1(заливка)
                self.canv.itemconfig(self.txt_BPK1, fill='#993333')   #Активизация БПК-1(текст)
                self.bpk1_and_reg2_on()                                   #Активизация БПК-1 и Рег-2

        if self.current_comm[0:8] == '00101010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В ВЫХ.РЕГ. (пряма адр)
            pass
                
        if self.current_comm[0:8] == '00110010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В РЕГ1 (пряма адр)
            pass
        
        if self.current_comm[0:8] == '00111010':    #ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ЯП (прямая адр)
            self.bpk2_off()
            self.akkum.configure(text='00000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
            self.canv.itemconfig(self.rest_akkum, outline='#aaaaaa',width=2)
            self.value_akkum = 0
        
        if self.current_comm[0:8] == '01000010' or self.current_comm[0:8] == '01001010':    #БЕЗУСЛОВНЫЙ или УСЛОВНЫЙ ПЕРЕХОД (прямая адр)
            pass
        
        if self.current_comm[0:8] == '01110000':                        #'1011' - ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ВЫХ.РЕГ
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.arr_ron2, fill='#dddddd')   #Выкл стрелки в Вых.Рег
                self.canv.itemconfig(self.arr_upr5,fill='#dddddd')    #Выкл упр сигнала к Вых.Рег.  
        
        if self.current_comm[0:8] == '01111000':    #Остан
            pass
        
        if self.current_comm[0:8] == '10000000':    #IRET
            pass
        
        if self.current_comm[0:5] == '10001':       #сохранение
            pass
        
        if self.current_comm[0:5] == '10010':       #Пересыл из вых.рег в ЯП
            pass
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            pass
        
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.lin7, fill='#dddddd')
            self.canv.itemconfig(self.arr_lin6, fill='#dddddd')
            self.canv.itemconfig(self.arrow5,fill='#cccccc')
            self.canv.itemconfig(self.lin3, fill='#dddddd')        
            self.canv.itemconfig(self.arrow6,fill='#ff8800')
            self.canv.itemconfig(self.num_5, fill='#FFD8CC')          #Номер такта off
            self.canv.itemconfig(self.num_6, fill='#993333')          #Номер такта on  
            if self.btn_run_prog['text'] == 'СТАРТ':
                self.after(300, self.click_takt)
        self.canv.itemconfig(self.val_sm_adr, text='', fill='grey') 
    def step7(self):
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001', '010']:  #СЛОЖ,ВЫЧ (ЯП)+(РЕГ-1),ОТРИЦ(НЕПОСРЕДСТВ, ПРЯМ АДР)р ОДНОАДР
            self.trigzn_and_dsh0_off()                       #Выкл ТрЗн и Дш"0"
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.off_arr_deshifr()                           #
                self.omega_func(1)
                
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['001']: #########СЛОЖЕН или ВЫЧИТ, И, ИЛИ, МОД-2 (НЕПОСРЕДСТВ АДР) ДВУХАДР#########
            self.sign_rsost_in_uu()
            
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010', '011', '100']: #СЛОЖЕНИЕ, ВЫЧИТАНИЕ, И, ИЛИ, МОД-2 (ПРЯМАЯ, КОСВ, ОТН АДР) ДВУХАДР
            self.sum_processing(self.current_comm[0:8])
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.canv.itemconfig(self.rest_reg_adr, outline='#aaaaaa', width=2)
                
        if self.current_comm[0:8] == '00101010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В ВЫХ.РЕГ. (прямая адр)
           pass
                
        if self.current_comm[0:8] == '00110010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В РЕГ1 (прямая адр)
            pass
    
        if self.current_comm[0:8] == '00111010':  #ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ЯП (прямая адр) 
            pass
    
        if self.current_comm[0:8] == '01000010' or self.current_comm[0:8] == '01001010':    #БЕЗУСЛОВНЫЙ или УСЛОВНЫЙ ПЕРЕХОД (прямая адр)
            pass
       
        if self.current_comm[0:8] == '01110000':    #'1011' - Пересыл из Аккумулятора в РОН
            pass
        
        if self.current_comm[0:8] == '01111000':    #Остан
            pass
        
        if self.current_comm[0:8] == '10000000':    #IRET
            pass
        
        if self.current_comm[0:5] == '10010':       #Пересыл из вых.рег в ЯП
            pass
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            pass
        
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.arrow6,fill='#cccccc')
            self.canv.itemconfig(self.arrow7,fill='#ff8800')
            self.canv.itemconfig(self.num_6, fill='#FFD8CC')          #Номер такта off
            self.canv.itemconfig(self.num_7, fill='#993333')          #Номер такта on  
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    def step8(self):
        if self.current_comm[0:5] in ['00001', '00010', '01010'] and self.current_comm[5:8] in ['001', '010']: #СЛОЖ,ВЫЧ (ЯП) с (АКК),ОТРИЦ (ПРЯМАЯ и НЕПОСРЕДСТВ) ОДНОАДР
                pass
              
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['001']: #СЛОЖЕНИЕ, ВЫЧИТ,лог."И",лог."ИЛИ",слож.МОД-2 (НЕПОСРЕДСТВЕННАЯ АДР) ДВУХАДР
            self.trigzn_and_dsh0_off()                       #Выкл ТрЗн и Дш"0"
            self.off_arr_deshifr()     
            
        if self.current_comm[0:5] in ['00011', '00100', '01011', '01100', '01101'] and self.current_comm[5:8] in ['010', '011', '100']:    #СЛОЖЕН или ВЫЧИТ,лог."И",лог."ИЛИ",слож.МОД-2 (ПРЯМАЯ или КОСВ ИЛИ ОТН) ДВУХАДР
            self.summ_and_akk_off()                          #Выкл сумматора и аккумулятора
            self.dsh0_and_regsost_on()                       #Активизация Дш"0" и Рег.Сост
            print(self.value_akkum)
            self.write_in_r_sost()                           #Запись в регистр состояния
            self.sign_rsost_in_uu()                          #Сигнал из Рег.Сост в УУ
            self.off_arr_deshifr()
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.reg_adr.configure(fg='#666666', bg='#F6F6F6', font='Courier 18')
                self.reg_adr.insert(0, '000000')
            
        if self.current_comm[0:8] == '00101010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В ВЫХ.РЕГ. (прямая адр)
            pass
            
        if self.current_comm[0:8] == '00110010':    #ПЕРЕСЫЛ ИЗ ЯП ЗУ В АКК. (прямая адр)
            pass
    
        if self.current_comm[0:8] == '00111010':    #ПЕРЕСЫЛ ИЗ АККУМУЛЯТОРА В ЯП (прямая адр)
            pass
        
        if self.current_comm[0:8] == '01000010' :   #БЕЗУСЛОВНЫЙ ПЕРЕХОД (прямая адр)
            self.sc = int(self.addr_forward,base=2)
            if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                self.bhk_off_rect_and_triang()
                
        if self.current_comm[0:8] == '01001010':    #УСЛОВНЫЙ ПЕРЕХОД (прямая адр)
            if self.value_akkum <= 0:
                self.sc = int(self.addr_forward,base=2)
                if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
                    self.bhk_off_rect_and_triang()
                
        if self.current_comm[0:8] == '01110000':    #'1011' - Пересыл из Аккумулятора в РОН
            pass
        
        if self.current_comm[0:8] == '01111000':    #Остан
            pass
        
        if self.current_comm[0:8] == '10000000':    #IRET
            self.switch_int('1')
        
        if self.current_comm[0:5] == '10010':       #Пересыл из вых.рег в ЯП
            pass
        if self.current_comm[0:8] == '10011000':                          #'01011' - Пересыл из Аккумулятора в Рег-1
            pass
        
        self.numb_takt = 0
        if self.btn_run_prog['text'] != 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.rest_r_com, fill='#f5f5f5',outline='#aaaaaa',width=2)
            self.r_com.configure(text='0000000000000000',font='Courier 20',fg='#666666',bg='#F6F6F6')
            self.canv.itemconfig(self.arr_rect23, fill='#dddddd')
            self.canv.itemconfig(self.rect23, outline='#aaaaaa',width=2)
            self.canv.itemconfig(self.arr_r_com, fill='#dddddd')
            self.canv.itemconfig(self.lin1, fill='#dddddd')
            self.canv.itemconfig(self.arr_vid_adr, fill='#dddddd')    #arr_vid_adr, lin1a
            self.canv.itemconfig(self.lin1a, fill='#dddddd')
            self.canv.itemconfig(self.line_sch_com2, fill='#dddddd')
            self.canv.itemconfig(self.arr_sch_com2, fill='#dddddd')
            self.off_arr_deshifr()
            self.canv.itemconfig(self.arrow7,fill='#cccccc')
            self.canv.itemconfig(self.arrow8,fill='#ff8800')
            self.canv.itemconfig(self.num_7, fill='#FFD8CC')          #Номер такта off
            self.canv.itemconfig(self.num_8, fill='#993333')          #Номер такта on
            self.change_color_nb_comm('#FFD8CC')
        if self.btn_run_prog['text'] == 'ВЫПОЛНИТЬ ЦИКЛ':
            self.canv.itemconfig(self.arrow9, fill='#dddddd')
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.after(300, self.click_takt)
    #Функции выполнения по режиму
    def click_takt(self):
        if not self.check:
            self.numb_takt += 1
            self.canv.itemconfig(self.rect_shc_tkt, outline='#ff8800', width=3)
            self.shc_tkt.configure(text=f'{self.numb_takt:04b}',font=('Courier',18,'bold'),fg='#0000ff',bg='#feffbd')
            if self.numb_takt == 1:   #ШАГ № 1
                self.step1()
            if self.numb_takt == 2:   #ШАГ № 2    
                self.step2()
            if self.numb_takt == 3:   #ШАГ № 3
                self.step3()
            if self.numb_takt == 4:   #ШАГ № 4
                self.step4()
            if self.numb_takt == 5:   #ШАГ № 5
                self.step5()
            if self.numb_takt == 6:   #ШАГ № 6
                self.step6()
            if self.numb_takt == 7:   #ШАГ № 7
                self.step7()
            if self.numb_takt == 8:   #ШАГ № 8
                self.step8()
    def click_cykl(self):
        self.step1()
        self.step2()
        self.step3()
        self.step4()
        self.step5()
        self.step6()
        self.step7()
        self.step8()
    def run(self):
        if self.btn_run_prog['text'] == 'СТАРТ':
            self.btn_run_prog.configure(state="disabled")
            self.tact_btn.configure(state="disabled")
            self.cikl_btn.configure(state="disabled")
            self.click_takt()
        elif self.btn_run_prog['text'] == 'ВЫПОЛНИТЬ ТАКТ':
            self.cikl_btn.configure(state="disabled")
            self.click_takt()
        else:
            self.click_cykl()
app = mainWin()
app.mainloop()

