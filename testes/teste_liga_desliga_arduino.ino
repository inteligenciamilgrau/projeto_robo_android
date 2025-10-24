// Define uma constante para o pino do LED, facilitando a leitura do código.
// A maioria das placas Arduino (Uno, Nano, Mega) tem um LED embutido no pino 13.
const int ledPin = 13;

void setup() {
  // Inicia a comunicação serial com a mesma velocidade (baudrate) do script Python.
  // É crucial que os dois lados (Python e Arduino) usem a mesma velocidade.
  Serial.begin(9600);

  // Configura o pino do LED como uma saída (OUTPUT).
  pinMode(ledPin, OUTPUT);

  // Garante que o LED comece desligado para ter um estado inicial conhecido.
  digitalWrite(ledPin, LOW);
  
  // Envia uma mensagem inicial para o monitor serial para sabermos que está pronto.
  Serial.println("Arduino pronto para receber comandos.");
}

void loop() {
  // A função loop() roda continuamente.
  
  // Verifica se existe algum dado disponível para ser lido na porta serial.
  // Serial.available() retorna o número de bytes na fila de recebimento.
  if (Serial.available() > 0) {
    
    // Lê o primeiro byte (caractere) disponível que chegou.
    char command = Serial.read();

    // Compara o caractere recebido com '1'.
    if (command == '1') {
      // Se for '1', liga o LED. HIGH envia 5V para o pino.
      digitalWrite(ledPin, HIGH);
      // Envia uma mensagem de confirmação de volta para o script Python.
      Serial.println("Ligou o LED.");
    }
    // Se não for '1', compara o caractere recebido com '0'.
    else if (command == '0') {
      // Se for '0', desliga o LED. LOW envia 0V para o pino.
      digitalWrite(ledPin, LOW);
      // Envia uma mensagem de confirmação de volta para o script Python.
      Serial.println("Desligou o LED.");
    }
    // Se receber qualquer outro caractere, ele será ignorado.
  }
}
