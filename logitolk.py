import base64
import io
import threading
from socket import socket, AF_INET, SOCK_STREAM

from PIL import Image
from customtkinter import *
ScalingTracker.deactivate_automatic_dpi_awareness = True

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("600x400")
        self.title("Spark")
        self.label = None

        # --- БОКОВЕ МЕНЮ ---
        self.menu_frame = CTkFrame(self, width=41, height=300, fg_color="#14141C")
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0,y=0)

        self.is_show_menu = False
        self.speed_anim_menu = -5

        # Кнопка для відкриття/закриття меню
        self.logo_img = CTkImage(Image.open("logo.jpeg"), size=(24, 24))
        self.btn = CTkButton(self, text='', image=self.logo_img, command=self.toggle_show_menu, width=30,fg_color="transparent", hover_color="#009624")
        self.btn.place(x=0, y=0)
        # --- ОСНОВНА ЧАСТИНА ЧАТУ ---
        self.chat_field = CTkScrollableFrame(self, fg_color="#181824")
        self.chat_field.place(x=0, y=0)

        self.message_entry = CTkEntry(self,placeholder_text="Введіть текст...")
        self.message_entry.place(x=0, y=0)

        self.send_button = CTkButton(self, text=">", width=40, height=40, fg_color="#00C853", hover_color="#009624", command=self.send_message)
        self.send_button.place(x=0, y=50)
        self.bind("<Return>", lambda e: self.send_message())

        # Запускаємо адаптивне компонування
        self.open_img_button = CTkButton(self, text='📎', width=50, height=40, command=self.open_image,)
        self.open_img_button.place(x=0, y=0)
        self.adaptive_ui()
        self.add_message("Програму запущено", color = "green", anchor="n")

        # Домашня робота, зробити щоб працювало
        self.username = 'Bogdan'
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('2.tcp.ngrok.io', 23456))
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
            self.add_message(f"Успішне підключення", color="blue", anchor='n')
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}", color="red", anchor='n')


    # --- ЛОГІКА ПЕРЕМИКАННЯ МЕНЮ ---
    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_anim_menu *= -1
            self.show_menu()

            self.label.destroy()
            self.btn_name.destroy()
            self.entry.destroy()
        else:
            self.is_show_menu = True
            self.speed_anim_menu *= -1
            self.show_menu()

            self.label = CTkLabel(self.menu_frame, text="Name")
            self.label.pack(pady=30)
            self.entry = CTkEntry(self.menu_frame, placeholder_text="Введи нове звание")
            self.entry.pack()
            self.btn_name = CTkButton(self.menu_frame, text = "Save Name", command=self.save_name)
            self.btn_name.pack()

    # --- АНІМАЦІЯ ВІДКРИТТЯ/ЗАКРИТТЯ МЕНЮ ---
    def show_menu(self):
        self.menu_frame.configure(width=self.menu_frame.winfo_width()+self.speed_anim_menu)
        if not  self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
            self.after(10, self.show_menu)
        elif self.menu_frame.winfo_width() >= 51 and not self.is_show_menu:
            self.after(10, self.show_menu)

    # --- АДАПТИВНЕ КОМПОНУВАННЯ ---
    def adaptive_ui(self):
        # Висота меню завжди дорівнює висоті вікна
        self.menu_frame.configure(height=self.winfo_height())

        self.chat_field.place(x = self.menu_frame.winfo_width())
        self.chat_field.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width() - 20,
            height=self.winfo_height() - 40
        )

        self.send_button.place(x = self.winfo_width() - 40, y = self.winfo_height()- 40)
        self.message_entry.place(x = self.menu_frame.winfo_width(), y = self.send_button.winfo_y())

        self.message_entry.configure(height=self.send_button.winfo_height(),
                                     width = self.winfo_width() - self.send_button.winfo_width()-self.menu_frame.winfo_width())

        self.open_img_button.place(x=self.winfo_width() - 105, y=self.send_button.winfo_y())

        self.after(50, self.adaptive_ui)



    # --- ЗБЕРЕЖЕННЯ ІМЕНІ #new

    def save_name(self):
        new_name = self.entry.get().strip()
        if new_name:
            self.username = new_name
            self.add_message(f"Ваш новий нік: {self.username}", color="gray", anchor='n')




    # --- Відображення повідомлення
    def add_message(self, message, img=None, color ='grey',anchor='w' ):
        message_frame = CTkFrame(self.chat_field, fg_color=color, corner_radius=15)
        message_frame.pack(pady=5, anchor=anchor)
        wrapleng_size = self.winfo_width() - self.menu_frame.winfo_width()-40
        if not img:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color='white', justify='left').pack(padx=10, pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=wrapleng_size,
                     text_color='white', image=img, compound='top',
                     justify='left').pack(padx=10, pady=5)


    # --- Надсилання повідомлення
    def send_message(self):
        message = self.message_entry.get().strip()
        if message:
            self.add_message( f"{self.username}:{message}", color="blue", anchor='e')
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.send(data.encode('utf-8'))
            except:
                self.add_message("Помилка відправлення повідомлення", color="red", anchor='n')
        self.message_entry.delete(0, "end")

    # --- Підключення для отримання повідомлення
    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode('utf-8', errors='ignore')

                while "\n" in buffer:
                    line,buffer = buffer.split("\n",1)
                    self.handle_line(line.strip())
            except:
                pass


    # --- Підключення для відображення повідомлення
    def handle_line(self, line):
        if not line:
            return

        parts = line.split("@")
        msg_type = parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                autor = parts[1]
                message = parts[2]
                self.add_message(f'{autor}:{message}', color="#009624", anchor='w')

        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                b64_img = parts[3]
                try:
                    img_data = base64.b64decode(b64_img)
                    pil_img = Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300, 300))
                    self.add_message(f"{author} надіслав(ла) зображення: {filename}", img=ctk_img, color="purple",
                                     anchor='w')
                except Exception as e:
                    self.add_message(f"Помилка відображення зображення: {e}")



    # --- Підключення для відправки картинок
    def open_image(self):
        file_name = filedialog.askopenfilename()
        if not file_name:
            return
        try:
            with open(file_name, "rb") as f:
                raw = f.read()
            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.username}@{short_name}@{b64_data}\n"
            self.sock.sendall(data.encode())
            self.add_message('', CTkImage(light_image=Image.open(file_name), size=(300, 300)), anchor='n')


        except Exception as e:
            self.add_message(f"Не вдалося надіслати зображення: {e}")

# --- ЗАПУСК ---
app = MainWindow()
app.mainloop()