import customtkinter as ctk
import serial
import serial.tools.list_ports

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class ControlArduino(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Control Arduino con LCD - LED y Servo")
        self.geometry("680x420")
        self.resizable(False, False)

        self.serial_port = None
        self.conectado = False

        self.build_ui()
        self.refrescar_puertos()


    def build_ui(self):

        self.panel_izq = ctk.CTkFrame(self, width=210, fg_color="#2d2d2d", corner_radius=0)
        self.panel_izq.pack(side="left", fill="y")
        self.panel_izq.pack_propagate(False)

        self.lbl_estado = ctk.CTkLabel(
            self.panel_izq,
            text="DESCONECTADO",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#e03030"
        )
        self.lbl_estado.pack(pady=(20, 6), padx=14, anchor="w")

        self.cbo_puerto = ctk.CTkComboBox(
            self.panel_izq,
            width=185,
            values=[],
            state="readonly"
        )
        self.cbo_puerto.pack(pady=(0, 8), padx=14)

        self.btn_conectar = ctk.CTkButton(
            self.panel_izq,
            text="CONECTAR",
            width=185,
            height=38,
            fg_color="#1e78c8",
            hover_color="#1560a8",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self.conectar
        )
        self.btn_conectar.pack(pady=(0, 6), padx=14)

        self.btn_desconectar = ctk.CTkButton(
            self.panel_izq,
            text="DESCONECTAR",
            width=185,
            height=38,
            fg_color="#6e6e6e",
            hover_color="#555555",
            font=ctk.CTkFont(size=11, weight="bold"),
            state="disabled",
            command=self.desconectar
        )
        self.btn_desconectar.pack(pady=(0, 14), padx=14)

        self.frame_info = ctk.CTkFrame(self.panel_izq, fg_color="#262626", corner_radius=8)
        self.frame_info.pack(pady=(0, 10), padx=14, fill="x")

        ctk.CTkLabel(
            self.frame_info,
            text="INFORMACIÓN",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#aaaaaa"
        ).pack(anchor="w", padx=10, pady=(8, 2))

        self.lbl_puerto = ctk.CTkLabel(
            self.frame_info,
            text="Puerto: —",
            font=ctk.CTkFont(size=10),
            text_color="#aaaaaa"
        )
        self.lbl_puerto.pack(anchor="w", padx=10)

        self.lbl_baud = ctk.CTkLabel(
            self.frame_info,
            text="Baud rate: 9600",
            font=ctk.CTkFont(size=10),
            text_color="#aaaaaa"
        )
        self.lbl_baud.pack(anchor="w", padx=10, pady=(0, 8))

        self.lbl_log = ctk.CTkLabel(
            self.panel_izq,
            text="Sin comandos",
            font=ctk.CTkFont(size=9),
            text_color="#888888",
            wraplength=185,
            justify="left"
        )
        self.lbl_log.pack(side="bottom", pady=14, padx=14, anchor="w")

        self.panel_der = ctk.CTkFrame(self, fg_color="#373737", corner_radius=0)
        self.panel_der.pack(side="right", fill="both", expand=True)

        frame_led = ctk.CTkFrame(self.panel_der, fg_color="#1e1e1e", corner_radius=10)
        frame_led.pack(fill="x", padx=14, pady=(14, 8))

        ctk.CTkLabel(
            frame_led,
            text="CONTROL LED",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=(12, 10))

        fila_led = ctk.CTkFrame(frame_led, fg_color="transparent")
        fila_led.pack(pady=(0, 14))

        self.btn_encender = ctk.CTkButton(
            fila_led,
            text="ENCENDER",
            width=150, height=65,
            fg_color="#329632",
            hover_color="#267a26",
            font=ctk.CTkFont(size=12, weight="bold"),
            state="disabled",
            command=lambda: self.enviar_comando('b')
        )
        self.btn_encender.pack(side="left", padx=20)

        self.btn_apagar = ctk.CTkButton(
            fila_led,
            text="APAGAR",
            width=150, height=65,
            fg_color="#c82020",
            hover_color="#a01818",
            font=ctk.CTkFont(size=12, weight="bold"),
            state="disabled",
            command=lambda: self.enviar_comando('a')
        )
        self.btn_apagar.pack(side="left", padx=20)

        frame_servo = ctk.CTkFrame(self.panel_der, fg_color="#1e1e1e", corner_radius=10)
        frame_servo.pack(fill="x", padx=14, pady=(0, 14))

        ctk.CTkLabel(
            frame_servo,
            text="CONTROL SERVO",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=(12, 10))

        fila_servo = ctk.CTkFrame(frame_servo, fg_color="transparent")
        fila_servo.pack(pady=(0, 14))

        self.btn_iniciar = ctk.CTkButton(
            fila_servo,
            text="INICIAR",
            width=150, height=65,
            fg_color="#00b4dc",
            hover_color="#0090b0",
            text_color="#000000",
            font=ctk.CTkFont(size=12, weight="bold"),
            state="disabled",
            command=lambda: self.enviar_comando('d')
        )
        self.btn_iniciar.pack(side="left", padx=20)

        self.btn_detener = ctk.CTkButton(
            fila_servo,
            text="DETENER",
            width=150, height=65,
            fg_color="#6e6e6e",
            hover_color="#555555",
            font=ctk.CTkFont(size=12, weight="bold"),
            state="disabled",
            command=lambda: self.enviar_comando('c')
        )
        self.btn_detener.pack(side="left", padx=20)


    def refrescar_puertos(self):
        puertos = [p.device for p in serial.tools.list_ports.comports()]
        self.cbo_puerto.configure(values=puertos if puertos else ["Sin puertos"])
        if puertos:
            self.cbo_puerto.set(puertos[0])

    def conectar(self):
        puerto = self.cbo_puerto.get()
        if not puerto or puerto == "Sin puertos":
            self.lbl_log.configure(text="⚠ Selecciona un puerto COM")
            return
        try:
            self.serial_port = serial.Serial(puerto, 9600, timeout=0.5)
            self.conectado = True

            self.lbl_estado.configure(text="CONECTADO", text_color="#32c832")
            self.lbl_puerto.configure(text=f"Puerto: {puerto}")
            self.lbl_log.configure(text="Conexión establecida.")

            self.btn_conectar.configure(state="disabled")
            self.btn_desconectar.configure(state="normal")
            self.cbo_puerto.configure(state="disabled")
            self._set_controles(True)

        except Exception as ex:
            self.lbl_log.configure(text=f"Error: {ex}")

    def desconectar(self):
        try:
            if self.serial_port and self.serial_port.is_open:
                self.serial_port.close()
        except:
            pass
        finally:
            self.serial_port = None
            self.conectado = False

            self.lbl_estado.configure(text="DESCONECTADO", text_color="#e03030")
            self.lbl_puerto.configure(text="Puerto: —")
            self.lbl_log.configure(text="Desconectado.")

            self.btn_conectar.configure(state="normal")
            self.btn_desconectar.configure(state="disabled")
            self.cbo_puerto.configure(state="readonly")
            self._set_controles(False)
            self.refrescar_puertos()

    def enviar_comando(self, cmd: str):
        if not self.serial_port or not self.serial_port.is_open:
            return
        try:
            self.serial_port.write(cmd.encode())
            nombres = {'b': 'LED Encender', 'a': 'LED Apagar',
                       'd': 'Servo Iniciar', 'c': 'Servo Detener'}
            self.lbl_log.configure(text=f"Cmd: '{cmd}' → {nombres.get(cmd, '?')}")
        except Exception as ex:
            self.lbl_log.configure(text=f"Error: {ex}")

    def _set_controles(self, estado: bool):
        s = "normal" if estado else "disabled"
        self.btn_encender.configure(state=s)
        self.btn_apagar.configure(state=s)
        self.btn_iniciar.configure(state=s)
        self.btn_detener.configure(state=s)


if __name__ == "__main__":
    app = ControlArduino()
    app.mainloop()
