let ws;
let token;
let currentUser; // შენს username-სთვის self messages

// Login function
function login() {
    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();

    if(!username || !password){
        alert("Fill username and password");
        return;
    }

    fetch('/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    })
    .then(res => {
        if(!res.ok) throw new Error("Login failed");
        return res.json();
    })
    .then(data => {
        token = data.access_token;
        currentUser = username;
        startWS();
        document.getElementById("login").style.display = 'none';
        document.getElementById("chat").style.display = 'block';
    })
    .catch(err => alert(err.message));
}

// Start WebSocket connection
function startWS() {
    ws = new WebSocket(`ws://${location.host}/ws?token=${token}`);

    ws.onopen = () => console.log("Connected to chat server");
    ws.onclose = () => console.log("Disconnected from server");

    ws.onmessage = ev => {
        const msg = JSON.parse(ev.data);
        const div = document.getElementById("messages");

        if(msg.type === "message") {
            const selfClass = (msg.data.from === currentUser) ? 'self' : '';
            const timestamp = new Date(msg.data.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            div.innerHTML += `<div class="${selfClass}">${msg.data.from}: ${msg.data.text} <span class="timestamp">${timestamp}</span></div>`;
            div.scrollTop = div.scrollHeight; // scroll to bottom
        } else if(msg.type === "typing") {
            console.log(`${msg.user} is typing...`);
        }
    };
}

// Join a room
function join(room){
    if(ws && ws.readyState === WebSocket.OPEN){
        ws.send(JSON.stringify({action: "join", room}));
    }
}

// Send a message
function send(){
    const text = document.getElementById("msg").value.trim();
    if(!text) return;

    if(ws && ws.readyState === WebSocket.OPEN){
        ws.send(JSON.stringify({action:"message", room:"general", text}));
        document.getElementById("msg").value = "";
    }
}

// Optional: detect typing
document.getElementById("msg").addEventListener("input", () => {
    if(ws && ws.readyState === WebSocket.OPEN){
        ws.send(JSON.stringify({action:"typing", room:"general"}));
    }
});
