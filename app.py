from flask import Flask, render_template, request, jsonify
import subprocess
import threading
import os

app = Flask(__name__)

# Folder untuk simpan hasil scan
if not os.path.exists('results'):
    os.makedirs('results')

def execute_scan(target):
    try:
        print(f"[*] Starting Mission on: {target}")
        
        # 1. Subdomain Discovery
        subprocess.run(f"subfinder -d {target} -o results/{target}_subs.txt", shell=True)
        
        # 2. Vulnerability Scanning (Nuclei)
        # Kita pake template 'cves,vulnerabilities' biar fokus ke yang bahaya
        subprocess.run(f"nuclei -l results/{target}_subs.txt -t vulnerabilities -o results/{target}_vuln.txt", shell=True)
        
        # 3. SQL Injection Auto-Scan (Sqlmap)
        # Scanning otomatis dengan mode batch (tanpa tanya-tanya)
        subprocess.run(f"sqlmap -m results/{target}_subs.txt --batch --dbs --level 2 --risk 1 > results/{target}_sqlmap.txt", shell=True)
        
        print(f"[+] Mission Accomplished for {target}")
    except Exception as e:
        print(f"[!] Error: {str(e)}")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def start_scan():
    data = request.json
    target = data.get('target')
    if not target:
        return jsonify({"error": "Target is required"}), 400
    
    # Jalankan di background agar web tidak loading lama
    thread = threading.Thread(target=execute_scan, args=(target,))
    thread.start()
    
    return jsonify({"status": "Infiltrating", "message": f"Scanning {target} in background..."})

if __name__ == '__main__':
    # Pakai port 5000 (standard Flask)
    app.run(host='0.0.0.0', port=5000, debug=True)
