// backend/static/main.js
const DEMO_USER = "admin", DEMO_PASS = "1234";
document.getElementById('loginBtn').addEventListener('click', ()=>{
  const u = document.getElementById('username').value.trim();
  const p = document.getElementById('password').value.trim();
  if(u===DEMO_USER && p===DEMO_PASS){
    window.location.href = '/questions';
  } else {
    alert("Invalid credentials. Use demo or continue as guest.");
  }
});
document.getElementById('guestBtn').addEventListener('click', ()=> window.location.href='/questions');
