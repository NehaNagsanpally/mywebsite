from flask import Flask, request, jsonify
import google.generativeai as genai, re

genai.configure(api_key="AQ.Ab8RN6LnD6ovHherQ1d24fb3c5n0YwhQeZrH9Z3S2eXayUX3jw")
model = genai.GenerativeModel("gemini-3.5-flash-lite")
app = Flask(__name__)

HTML = """<!DOCTYPE html><html><head><title>Free AI Practice - Extreme</title>
<style>body{font-family:Arial;background:#f4f6f8;margin:0}.top{background:#0f172a;color:white;padding:20px;text-align:center}.box{max-width:850px;margin:20px auto;background:white;padding:20px;border-radius:12px}.modes button{padding:10px 14px;border:none;border-radius:20px;background:#e2e8f0;margin:3px;font-weight:bold;cursor:pointer}.modes button.active{background:#0f172a;color:white}#chat{height:350px;overflow-y:auto;border:1px solid #ddd;padding:10px;border-radius:10px;margin-top:12px}.msg{margin:8px 0;padding:10px;border-radius:10px;max-width:88%}.user{background:#dcfce7;margin-left:auto;text-align:right}.bot{background:#f1f5f9}.score{background:#fef3c7;border:2px solid #f59e0b;padding:10px;border-radius:8px;margin-top:6px;font-weight:bold;font-size:18px;text-align:center}input{width:55%;padding:10px;border-radius:8px;border:1px solid #ccc}.btn{background:#0f172a;color:white;padding:10px 14px;border-radius:8px;border:none;cursor:pointer;margin:2px}.mic{background:#dc2626}.voice{background:#2563eb}.finish{background:#16a34a}</style>
</head><body><div class="top"><h1>Free AI Practice - EXTREME</h1><p>Client | Presentation | Interview + Score + Voice</p></div>
<div class="box"><p><b>Select Mode:</b></p><div class="modes"><button onclick="setMode('client',this)" class="active">1. Client Meeting</button><button onclick="setMode('present',this)">2. Presentation</button><button onclick="setMode('interview',this)">3. Interview</button></div>
<label><input type="checkbox" id="voiceOut" checked> AI Voice ON</label>
<label><input type="checkbox" id="scoreOn" checked> Score ON</label>
<div id="chat"></div><br>
<input id="input" placeholder="Type or Speak...">
<button class="btn" onclick="send()">Send</button>
<button class="btn mic" id="micBtn" onclick="toggleVoice()">Speak / Stop</button>
<button class="btn voice" onclick="speakLast()">Hear Again</button>
<button class="btn finish" onclick="finishTest()">🏁 Finish & Score</button>
</div>
<script>
let mode='client';let chat=document.getElementById('chat');let lastBot='';let recognition=null;let finalText='';let isListening=false;
function setMode(m,btn){mode=m;document.querySelectorAll('.modes button').forEach(b=>b.classList.remove('active'));btn.classList.add('active');chat.innerHTML='';if(m=='client') addMsg('bot',"Hello, I am your Client. Why is my sales report late? Explain to me.");if(m=='present') addMsg('bot',"Start your Presentation. What is your main point?");if(m=='interview') addMsg('bot',"Hello, I am your Interviewer. Tell me about yourself.");}
function addMsg(w,t){let d=document.createElement('div');d.className='msg '+w;d.innerText=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;if(w=='bot'){lastBot=t;if(document.getElementById('voiceOut').checked) speak(t);}}
function speak(text){try{let u=new SpeechSynthesisUtterance(text);u.lang='en-IN';u.rate=1;speechSynthesis.cancel();speechSynthesis.speak(u);}catch(e){}}
function speakLast(){if(lastBot) speak(lastBot);}
function toggleVoice(){if(!isListening){isListening=true;document.getElementById('micBtn').innerText='STOP - Listening...';startVoice();}else{isListening=false;document.getElementById('micBtn').innerText='Speak / Stop';if(recognition) recognition.stop();document.getElementById('input').placeholder='Stopped. Press SEND';}}
function startVoice(){let Rec=window.SpeechRecognition||window.webkitSpeechRecognition;if(!Rec){alert("Use Chrome");isListening=false;return;}recognition=new Rec();recognition.lang='en-IN';recognition.continuous=true;recognition.interimResults=true;finalText=document.getElementById('input').value;document.getElementById('input').placeholder='Listening... Speak then click STOP';recognition.onresult=function(e){let interim='';for(let i=e.resultIndex;i<e.results.length;i++){if(e.results[i].isFinal) finalText+=e.results[i][0].transcript+' ';else interim+=e.results[i][0].transcript;}document.getElementById('input').value=finalText+interim;};recognition.onend=function(){if(isListening){try{recognition.start();}catch(err){}}};recognition.start();}
async function send(){let inp=document.getElementById('input');if(!inp.value.trim())return;let t=inp.value;addMsg('user',t);inp.value='';addMsg('bot',"Typing...");let showScore=document.getElementById('scoreOn').checked;let res=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:t,mode:mode,score:showScore,finish:false})});let data=await res.json();chat.lastChild.remove();addMsg('bot',data.reply);if(data.score){let s=document.createElement('div');s.className='score';s.innerText='⭐ Score: '+data.score;chat.appendChild(s);chat.scrollTop=chat.scrollHeight;}}
async function finishTest(){addMsg('user',"Please stop and give my final score");addMsg('bot',"Calculating Final Score...");let res=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:"FINISH TEST - Give final score",mode:mode,score:true,finish:true})});let data=await res.json();chat.lastChild.remove();addMsg('bot',data.reply);let s=document.createElement('div');s.className='score';s.innerText='🏆 FINAL SCORE: '+data.score;chat.appendChild(s);chat.scrollTop=chat.scrollHeight;}
setMode('client',document.querySelector('.modes button'));
</script></body></html>"""

@app.route("/")
def home():
    return HTML

@app.route("/ask", methods=["POST"])
def ask():
    d = request.json
    msg = d.get("message", "")
    mode = d.get("mode", "client")
    need_score = d.get("score", True)
    is_finish = d.get("finish", False)

    if is_finish:
        base = f"You are English coach for {mode}. The practice is FINISHED. Give final feedback in 3 lines: 1) What was good 2) What to improve 3) Final score. User last message: {msg}"
    elif mode == "client":
        base = f"You are an angry client. Reply short (2-3 lines), then ask next tough question. Do NOT end conversation. User: {msg}"
    elif mode == "present":
        base = f"You are audience. Give short feedback (2-3 lines), then ask next question. Do NOT end conversation. User: {msg}"
    else:
        base = f"You are interviewer. Reply short (2-3 lines), then ask next interview question. Do NOT end conversation. User: {msg}"

    if need_score:
        base += " At the end, on a NEW line write exactly: SCORE: 7/10 - one line tip"

    try:
        full = model.generate_content(base).text
        # FIXED: Accept SCORE, Score, score, SCORE - etc
        m = re.search(r"SCORE\s*[:\-]\s*(.*)", full, re.IGNORECASE)
        score = m.group(1).strip() if m else "7/10 - Good try, keep practicing"
        reply = re.sub(r"SCORE\s*[:\-].*", "", full, flags=re.IGNORECASE).strip()
        if not reply:
            reply = full
    except Exception as e:
        reply = "Error: " + str(e)
        score = ""
    return jsonify({"reply": reply, "score": score})

if __name__ == "__main__":
    app.run(debug=True)
