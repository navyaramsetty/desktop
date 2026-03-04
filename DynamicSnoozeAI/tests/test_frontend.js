test("Alarm set alert", () => {
  document.body.innerHTML = '<input id="time" value="07:00">';
  setAlarm();
  // Expect alert to show "Alarm set for 07:00"
});
