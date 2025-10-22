// client.js
const ws = new WebSocket("ws://localhost:8765");
const chat = document.getElementById("chat");

ws.onopen = () => {
  console.log("Conectado al servidor WebSocket");
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);

  // Si es historial
  if (data.history) {
    chat.innerHTML = ""; // limpiar
    data.history.forEach(msg => addMessage(msg.text));
  }

  // Si es mensaje nuevo
  if (data.text) {
    addMessage(data.text);
  }
};

function addMessage(text) {
  const msg = document.createElement("div");
  msg.classList.add("message");
  msg.textContent = text;
  chat.appendChild(msg);
  chat.scrollTop = chat.scrollHeight; // desplazar abajo
}

function sendMessage() {
  const box = document.getElementById("msgBox");
  const text = box.value;
  if (text.trim() !== "") {
    ws.send(JSON.stringify({ text }));
    box.value = "";
  }
}
