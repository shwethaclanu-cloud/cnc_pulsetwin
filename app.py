from flask import Flask, jsonify, render_template_string
import random
import time

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CNC PulseTwin | Smart Digital Twin</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
* { margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI', Arial, sans-serif; }
body { background:linear-gradient(135deg,#020617,#0f172a,#111827); color:white; padding:24px; }
header { display:flex; justify-content:space-between; align-items:center; margin-bottom:22px; }
h1 { font-size:34px; background:linear-gradient(90deg,#38bdf8,#a78bfa,#34d399); -webkit-background-clip:text; color:transparent; }
.subtitle { color:#cbd5e1; margin-top:6px; }
.live { background:#052e16; color:#4ade80; padding:10px 18px; border-radius:30px; border:1px solid #22c55e; font-weight:bold; }
.grid { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-bottom:20px; }
.card { background:rgba(30,41,59,.85); border:1px solid rgba(148,163,184,.25); border-radius:18px; padding:20px; box-shadow:0 10px 30px rgba(0,0,0,.35); }
.card h3 { color:#94a3b8; font-size:14px; text-transform:uppercase; letter-spacing:1px; }
.value { font-size:36px; font-weight:800; margin:10px 0 4px; }
.unit { color:#cbd5e1; font-size:14px; }
.blue { color:#38bdf8; } .orange { color:#fb923c; } .purple { color:#c084fc; } .green { color:#4ade80; }
.bar { height:10px; background:#1e293b; border-radius:20px; overflow:hidden; margin-top:12px; }
.fill { height:100%; border-radius:20px; transition:width .6s ease; }
.main { display:grid; grid-template-columns:2fr 1fr; gap:18px; }
canvas { width:100% !important; height:320px !important; }
.alert { padding:14px; border-radius:12px; margin-bottom:12px; font-weight:600; }
.good { background:#052e16; color:#86efac; border:1px solid #22c55e; }
.warn { background:#451a03; color:#fdba74; border:1px solid #f97316; }
.bad { background:#450a0a; color:#fca5a5; border:1px solid #ef4444; }
.machine { text-align:center; padding:10px; }
.machine-box { width:180px; height:180px; margin:15px auto; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:22px; font-weight:800; background:conic-gradient(#22c55e 0deg,#22c55e 300deg,#334155 300deg); }
.inner { width:135px; height:135px; background:#0f172a; border-radius:50%; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.footer { text-align:center; color:#94a3b8; margin-top:22px; font-size:14px; }
@media(max-width:900px){ .grid{grid-template-columns:1fr 1fr;} .main{grid-template-columns:1fr;} }
</style>
</head>
<body>

<header>
  <div>
    <h1>CNC PulseTwin</h1>
    <p class="subtitle">AI-Powered Digital Twin for Smart CNC Monitoring and Predictive Maintenance</p>
  </div>
  <div class="live">● LIVE MONITORING</div>
</header>

<section class="grid">
  <div class="card"><h3>Spindle Speed</h3><div class="value blue" id="speed">0</div><div class="unit">RPM</div><div class="bar"><div class="fill" id="speedBar" style="background:#38bdf8"></div></div></div>
  <div class="card"><h3>Temperature</h3><div class="value orange" id="temp">0</div><div class="unit">°C</div><div class="bar"><div class="fill" id="tempBar" style="background:#fb923c"></div></div></div>
  <div class="card"><h3>Vibration</h3><div class="value purple" id="vibration">0</div><div class="unit">mm/s</div><div class="bar"><div class="fill" id="vibBar" style="background:#c084fc"></div></div></div>
  <div class="card"><h3>Production Count</h3><div class="value green" id="parts">0</div><div class="unit">Parts Completed</div><div class="bar"><div class="fill" id="partBar" style="background:#4ade80"></div></div></div>
</section>

<section class="main">
  <div class="card">
    <h3>Real-Time Performance Trend</h3>
    <canvas id="chart"></canvas>
  </div>

  <div>
    <div class="card machine">
      <h3>Machine Health Score</h3>
      <div class="machine-box" id="healthRing"><div class="inner"><span id="health">0%</span><small>HEALTH</small></div></div>
      <p id="statusText">Checking machine...</p>
    </div>

    <div class="card" style="margin-top:18px">
      <h3>Smart Alerts</h3>
      <div id="alerts" style="margin-top:14px"></div>
      <p><b>Tool Wear:</b> <span id="toolWear">0%</span></p>
      <p style="margin-top:8px"><b>Power Usage:</b> <span id="power">0 kW</span></p>
      <p style="margin-top:8px"><b>OEE:</b> <span id="oee">0%</span></p>
    </div>
  </div>
</section>

<p class="footer">CNC PulseTwin • Industry 4.0 • Predictive Maintenance • Smart Manufacturing</p>

<script>
const ctx = document.getElementById('chart');
const chart = new Chart(ctx, {
  type:'line',
  data:{ labels:[], datasets:[
    { label:'Speed RPM', data:[], borderColor:'#38bdf8', tension:.4 },
    { label:'Temperature °C', data:[], borderColor:'#fb923c', tension:.4 },
    { label:'Vibration mm/s', data:[], borderColor:'#c084fc', tension:.4 }
  ]},
  options:{ responsive:true, plugins:{ legend:{ labels:{ color:'white' } } }, scales:{ x:{ ticks:{color:'#cbd5e1'} }, y:{ ticks:{color:'#cbd5e1'} } } }
});

async function loadData(){
  const res = await fetch('/api/data');
  const d = await res.json();

  speed.innerText = d.speed;
  temp.innerText = d.temperature;
  vibration.innerText = d.vibration;
  parts.innerText = d.parts;
  health.innerText = d.health + '%';
  toolWear.innerText = d.tool_wear + '%';
  power.innerText = d.power + ' kW';
  oee.innerText = d.oee + '%';
  statusText.innerText = d.status;

  speedBar.style.width = (d.speed/4000*100)+'%';
  tempBar.style.width = d.temperature+'%';
  vibBar.style.width = (d.vibration/5*100)+'%';
  partBar.style.width = (d.parts%100)+'%';

  const deg = d.health * 3.6;
  healthRing.style.background = `conic-gradient(#22c55e 0deg,#22c55e ${deg}deg,#334155 ${deg}deg)`;

  alerts.innerHTML = d.alerts.map(a => `<div class="alert ${a.type}">${a.message}</div>`).join('');

  chart.data.labels.push(new Date().toLocaleTimeString());
  chart.data.datasets[0].data.push(d.speed);
  chart.data.datasets[1].data.push(d.temperature);
if(chart.data.labels.length > 20){
chart.data.labels.shift();
chart.data.datasets.forEach(ds => ds.data.shift());
}
chart.update();
}
loadData();
setInterval(loadData, 1000);
</script>
</body>
</html>
"""

import random
import time
from flask import Flask, jsonify

app = Flask(__name__)
start_time = time.time()

@app.route("/")
def home():
    return HTML

@app.route("/api/data")
def api_data():
    elapsed = time.time() - start_time
    temperature = round(62 + random.uniform(-3, 5), 1)
    vibration = round(2.4 + random.uniform(-0.4, 0.7), 2)
    tool_wear = min(100, round(elapsed / 10, 1))
    health = max(0, round(100 - tool_wear * 0.4 - max(0, vibration - 2.5) * 8, 1))

    alerts = []
    if temperature > 66:
        alerts.append({"type": "warn", "message": "Temperature is rising"})
    if vibration > 2.9:
        alerts.append({"type": "danger", "message": "High vibration detected"})
    if not alerts:
        alerts.append({"type": "ok", "message": "Machine running normally"})

    return jsonify({
        "speed": round(1200 + random.uniform(-40, 40)),
        "temperature": temperature,
        "vibration": vibration,
        "parts": int(elapsed // 8),
        "health": health,
        "tool_wear": tool_wear,
        "power": round(7.5 + random.uniform(-0.5, 0.8), 1),
        "oee": round(86 + random.uniform(-3, 4), 1),
        "status": "Running",
        "alerts": alerts
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)