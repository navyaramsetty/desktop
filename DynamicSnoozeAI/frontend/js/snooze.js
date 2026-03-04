function moveSnoozeButton() {
  let snoozeBtn = document.getElementById("snooze");
  snoozeBtn.style.position = "absolute";
  snoozeBtn.style.top = Math.random() * window.innerHeight + "px";
  snoozeBtn.style.left = Math.random() * window.innerWidth + "px";
}

function snoozeAlarm() {
  alert("Snoozed!");
  moveSnoozeButton();
}

window.onload = moveSnoozeButton;
