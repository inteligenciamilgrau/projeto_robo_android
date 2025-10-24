import time
import kivy
from usb4a import usb
from usbserial4a import serial4a
import paho.mqtt.client as mqtt
import json

# --- Configurações do broker MQTT ---
broker = "test.mosquitto.org"
port = 1883
topic = "seu_topico"

# Variável global para armazenar o estado recebido do MQTT
mqtt_state = None

# Função chamada quando a conexão com o broker é estabelecida
def on_connect(client, userdata, flags, rc):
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
client.disconnect()
