import time
import kivy
from usb4a import usb
from usbserial4a import serial4a
import paho.mqtt.client as mqtt
import json

# --- Configurações do broker MQTT ---
broker = "test.mosquitto.org"
port = 1883
topic = "bob_do_img"

# Variável global para armazenar o estado recebido do MQTT
mqtt_state = None

# Função chamada quando a conexão com o broker é estabelecida
def on_connect(client, userdata, flaimport cv2
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.core.window import Window


class CameraApp(App):
    def build(self):
        self.capture = None
        self.is_running = False
        self.frame_event = None

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Widget da imagem da câmera
        self.img_widget = Image()
        layout.add_widget(self.img_widget)

        # Layout dos botões
        btn_layout = BoxLayout(size_hint=(1, 0.2), spacing=10)

        # Botão ligar/desligar
        self.btn_toggle = Button(text="Ligar Câmera")
        self.btn_toggle.bind(on_press=self.toggle_camera)
        btn_layout.add_widget(self.btn_toggle)

        # Botão sair
        btn_exit = Button(text="Sair")
        btn_exit.bind(on_press=self.exit_app)
        btn_layout.add_widget(btn_exit)

        layout.add_widget(btn_layout)

        return layout

    def toggle_camera(self, instance):
        if not self.is_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self):
        if self.is_running:
            return
        # Espera pequena para evitar travamento ao religar
        time.sleep(0.2)
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            self.btn_toggle.text = "Erro ao abrir câmera"
            return
        self.is_running = True
        self.btn_toggle.text = "Desligar Câmera"
        self.frame_event = Clock.schedule_interval(self.update_frame, 1.0 / 30.0)  # 30 FPS

    def stop_camera(self):
        if not self.is_running:
            return
        self.is_running = False
        if self.frame_event:
            Clock.unschedule(self.frame_event)
            self.frame_event = None
        if self.capture:
            self.capture.release()
            self.capture = None
        self.img_widget.texture = None
        self.btn_toggle.text = "Ligar Câmera"

    def update_frame(self, dt):
        if not self.is_running or not self.capture:
            return
        ret, frame = self.capture.read()
        if ret:
            frame = cv2.flip(frame, 0)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            buf = frame.tobytes()
            texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgb')
            texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
            self.img_widget.texture = texture
        else:
            # Se der erro, para automaticamente
            self.stop_camera()

    def exit_app(self, instance):
        """Para a câmera e fecha o app."""
        self.stop_camera()
        App.get_running_app().stop()
        Window.close()


if __name__ == "__main__":
    CameraApp().run()gs, rc):
    if rc == 0:
        print("Conectado com sucesso ao broker MQTT!")
        # Se inscreve no tópico
        client.subscribe(topic)
    else:
        print("Falha na conexão, código:", rc)

# Função chamada quando uma mensagem é recebida no tópico
def on_message(client, userdata, msg):
    global mqtt_state
    try:
        payload = msg.payload.decode('utf-8', errors='ignore').strip()
        data = json.loads(payload)  # Converte JSON para dicionário
        value = data.get('chatInput')  # Pega o campo correto

        if value in ['0', '1']:
            mqtt_state = value
            print(f"Mensagem MQTT recebida: {mqtt_state}")
        else:
            print(f"Valor chatInput inválido: {value!r}")

    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"Erro ao decodificar mensagem MQTT: {e}")

# Criação do cliente MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(broker, port, 60)
client.loop_start()  # Mantém o loop em background

# --- Lista dispositivos USB ---
usb_device_list = usb.get_usb_device_list()
usb_device_dict = {
    device.getDeviceName(): [
        device.getVendorId(),
        device.getManufacturerName(),
        device.getProductId(),
        device.getProductName()
    ] for device in usb_device_list
}
print("Dispositivos encontrados:")
print(usb_device_dict)

serial_port = None

if usb_device_list:
    device = usb_device_list[0]
    print(f"\n--- Tentando conectar ao dispositivo: {device.getDeviceName()} ---")

    if not usb.has_usb_permission(device):
        print("Solicitando permissão para o dispositivo USB...")
        usb.request_usb_permission(device)
        time.sleep(2)  # Aguarda permissão

    try:
        serial_port = serial4a.get_serial_port(
            device_name=device.getDeviceName(),
            baudrate=9600,
            bytesize=8,
            parity='N',
            stopbits=1,
            timeout=0.1
        )

        if serial_port.is_open:
            print(f"Porta serial {serial_port.name} aberta com sucesso!")
            print("--- Aguardando mensagens MQTT para enviar pela serial ---")

            while True:
                # Se recebeu algo do MQTT, envia pela serial
                if mqtt_state is not None:
                    serial_port.write(mqtt_state.encode('utf-8'))
                    print(f"Enviado para serial: {mqtt_state}")
                    mqtt_state = None  # Reseta o estado após enviar

                # Leitura contínua da serial (opcional)
                line = serial_port.readline()
                if line:
                    try:
                        data = line.decode('utf-8').strip()
                        print(f"Recebido da serial: {data}")
                    except UnicodeDecodeError:
                        print(f"Erro de decodificação da serial: {line}")

                time.sleep(0.01)

        else:
            print("Falha ao abrir a porta serial.")

    except Exception as e:
        print(f"Ocorreu um erro: {e}")

    finally:
        if serial_port and serial_port.is_open:
            serial_port.close()
            print("\n--- Porta serial fechada. ---")
else:
    print("Nenhum dispositivo USB encontrado.")

# Para o MQTT ao sair
client.loop_stop()
client.disconnect()import cv2
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.core.window import Window


class CameraApp(App):
    def build(self):
        self.capture = None
        self.is_running = False
        self.frame_event = None

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Widget da imagem da câmera
        self.img_widget = Image()
        layout.add_widget(self.img_widget)

        # Layout dos botões
        btn_layout = BoxLayout(size_hint=(1, 0.2), spacing=10)

        # Botão ligar/desligar
        self.btn_toggle = Button(text="Ligar Câmera")
        self.btn_toggle.bind(on_press=self.toggle_camera)
        btn_layout.add_widget(self.btn_toggle)

        # Botão sair
        btn_exit = Button(text="Sair")
        btn_exit.bind(on_press=self.exit_app)
        btn_layout.add_widget(btn_exit)

        layout.add_widget(btn_layout)

        return layout

    def toggle_camera(self, instance):
        if not self.is_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self):
        if self.is_running:
            return
        # Espera pequena para evitar travamento ao religar
        time.sleep(0.2)
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            self.btn_toggle.text = "Erro ao abrir câmera"
            return
        self.is_running = True
        self.btn_toggle.text = "Desligar Câmera"
        self.frame_event = Clock.schedule_interval(self.update_frame, 1.0 / 30.0)  # 30 FPS

    def stop_camera(self):
        if not self.is_running:
            return
        self.is_running = False
        if self.frame_event:
            Clock.unschedule(self.frame_event)
            self.frame_event = None
        if self.capture:
            self.capture.release()
            self.capture = None
        self.img_widget.texture = None
        self.btn_toggle.text = "Ligar Câmera"

    def update_frame(self, dt):
        if not self.is_running or not self.capture:
            return
        ret, frame = self.capture.read()
        if ret:
            frame = cv2.flip(frame, 0)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            buf = frame.tobytes()
            texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgb')
            texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
            self.img_widget.texture = texture
        else:
            # Se der erro, para automaticamente
            self.stop_camera()

    def exit_app(self, instance):
        """Para a câmera e fecha o app."""
        self.stop_camera()
        App.get_running_app().stop()
        Window.close()


if __name__ == "__main__":
    CameraApp().run()import cv2
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.core.window import Window


class CameraApp(App):
    def build(self):
        self.capture = None
        self.is_running = False
        self.frame_event = None

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Widget da imagem da câmera
        self.img_widget = Image()
        layout.add_widget(self.img_widget)

        # Layout dos botões
        btn_layout = BoxLayout(size_hint=(1, 0.2), spacing=10)

        # Botão ligar/desligar
        self.btn_toggle = Button(text="Ligar Câmera")
        self.btn_toggle.bind(on_press=self.toggle_camera)
        btn_layout.add_widget(self.btn_toggle)

        # Botão sair
        btn_exit = Button(text="Sair")
        btn_exit.bind(on_press=self.exit_app)
        btn_layout.add_widget(btn_exit)

        layout.add_widget(btn_layout)

        return layout

    def toggle_camera(self, instance):
        if not self.is_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self):
        if self.is_running:
            return
        # Espera pequena para evitar travamento ao religar
        time.sleep(0.2)
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            self.btn_toggle.text = "Erro ao abrir câmera"
            return
        self.is_running = True
        self.btn_toggle.text = "Desligar Câmera"
        self.frame_event = Clock.schedule_interval(self.update_frame, 1.0 / 30.0)  # 30 FPS

    def stop_camera(self):
        if not self.is_running:
            return
        self.is_running = False
        if self.frame_event:
            Clock.unschedule(self.frame_event)
            self.frame_event = None
        if self.capture:
            self.capture.release()
            self.capture = None
        self.img_widget.texture = None
        self.btn_toggle.text = "Ligar Câmera"

    def update_frame(self, dt):
        if not self.is_running or not self.capture:
            return
        ret, frame = self.capture.read()
        if ret:
            frame = cv2.flip(frame, 0)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            buf = frame.tobytes()
            texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgb')
            texture.blit_buffer(buf, colorfmt='rgb', bufferfmt='ubyte')
            self.img_widget.texture = texture
        else:
            # Se der erro, para automaticamente
            self.stop_camera()

    def exit_app(self, instance):
        """Para a câmera e fecha o app."""
        self.stop_camera()
        App.get_running_app().stop()
        Window.close()


if __name__ == "__main__":
    CameraApp().run()
