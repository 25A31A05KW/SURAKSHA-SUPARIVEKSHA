// SURAKSHA LIVE MONITOR
setInterval(fetchStatus, 800); // faster response

function fetchStatus() {
    fetch("http://127.0.0.1:5000/status")
    .then(res => res.json())
    .then(data => {

        let box = document.getElementById("statusBox");
        let btn = document.getElementById("okBtn");

        if (data.state === "DROWSY") {

            box.innerHTML = "DROWSY";
            box.className = "drowsy";
            btn.style.display = "inline-block";

            playAlert();

        } else {

            box.innerHTML = "SAFE";
            box.className = "safe";
            btn.style.display = "none";
        }
    })
    .catch(err => console.log("Connection error:", err));
}

// RESET BUTTON → BACKEND SAFE
function resetStatus() {
    fetch("http://127.0.0.1:5000/safe");
}

// ALERT SOUND
let audioPlayed = false;

function playAlert() {
    if (!audioPlayed) {
        let audio = new Audio("https://actions.google.com/sounds/v1/alarms/beep_short.ogg");
        audio.play();
        audioPlayed = true;

        setTimeout(() => {
            audioPlayed = false;
        }, 2000);
    }
}