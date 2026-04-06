from flask import Flask, render_template, request, jsonify, send_file
import subprocess
import os
import signal
import threading
import smtplib
import requests
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Global state
current_process = None
output_logs = []

@app.route('/')
def index():
    return render_template('index.html')

def send_report_email():
    sender = os.environ.get("EMAIL_SENDER")
    password = os.environ.get("EMAIL_PASSWORD")
    recipients = os.environ.get("EMAIL_RECIPIENTS")
    
    if not all([sender, password, recipients]):
        output_logs.append("\nEmail credentials not fully configured in .env. Skipping email.\n")
        return

    output_logs.append(f"\nSending HTML Report Email to {recipients}...\n")
    try:
        msg = EmailMessage()
        msg['Subject'] = 'Qubetics K6 API Load Test Report'
        msg['From'] = sender
        msg['To'] = recipients
        msg.set_content("Hello,\n\nThe recent Qubetics K6 Load Test has successfully completed. Please find the detailed HTML report attached.\n\nBest,\nQubetics Load Tester")

        with open('summary.html', 'rb') as f:
            html_data = f.read()
        msg.add_attachment(html_data, maintype='text', subtype='html', filename='Qubetics_LoadTest_Report.html')

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)

        output_logs.append("Email sent successfully!\n")
    except Exception as e:
        output_logs.append(f"Failed to send email: {str(e)}\n")

def send_google_chat_notification():
    webhook_url = os.environ.get("GOOGLE_CHAT_WEBHOOK_URL")
    if not webhook_url or webhook_url == "your_google_chat_webhook_url_here":
        output_logs.append("\nGoogle Chat webhook URL not correctly configured in .env. Skipping chat message.\n")
        return
        
    import json
    stats_text = ""
    try:
        if os.path.exists("summary.json"):
            with open("summary.json", "r") as f:
                stats = json.load(f)
                metrics = stats.get("metrics", {})
                reqs = metrics.get("http_reqs", {}).get("values", {}).get("count", 0)
                failed = metrics.get("http_req_failed", {}).get("values", {}).get("passes", 0)
                avg_time = metrics.get("http_req_duration", {}).get("values", {}).get("avg", 0)
                p95_time = metrics.get("http_req_duration", {}).get("values", {}).get("p(95)", 0)
                vus = metrics.get("vus_max", {}).get("values", {}).get("value", 0)
                if vus == 0:
                    vus = metrics.get("vus", {}).get("values", {}).get("max", 0)
                
                stats_text = f"\n\n*Quick Metrics:*\n• *Max Virtual Users:* {vus}\n• *Total Requests:* {reqs}\n• *Failed Requests:* {failed}\n• *Average Response Time:* {avg_time:.2f}ms\n• *p(95) Response:* {p95_time:.2f}ms"
    except Exception as e:
        stats_text = f"\n\n*Metrics parsing unavailable ({str(e)})*"

    output_logs.append("Sending notification to Google Chat...\n")
    try:
        message = {
            "text": f"📊 *Qubetics K6 API Load Test Completed*\n\nThe scheduled K6 load test run has successfully finished automatically natively within the automation framework. The detailed HTML summary report algorithm has compiled the graphical metrics and has automatically dispatched the file to the configured QA team's email recipients.{stats_text}"
        }
        
        response = requests.post(
            webhook_url,
            json=message,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        output_logs.append("Google Chat notification sent successfully!\n")
    except Exception as e:
        output_logs.append(f"Failed to send Google Chat message: {str(e)}\n")

@app.route('/api/run', methods=['POST'])
def run_k6():
    global current_process, output_logs
    
    if current_process and current_process.poll() is None:
        return jsonify({"status": "error", "message": "A test is already running!"}), 400
        
    data = request.json
    vus = data.get('vus', '10')
    duration = data.get('duration', '30s')
    base_url = data.get('base_url', 'https://evm-backend.qubetics.work')
    
    # Check for local k6 binary
    k6_bin = "./k6"
    if not os.path.exists(k6_bin):
        import shutil
        if shutil.which("k6"):
            k6_bin = "k6"
        else:
            return jsonify({"status": "error", "message": "k6 executable not found. It should have been downloaded by the setup automatically."}), 500

    env = os.environ.copy()
    env['VUS'] = str(vus)
    env['DURATION'] = str(duration)
    env['BASE_URL'] = base_url
    
    # Enable the native, sexy K6 web dashboard
    env['K6_WEB_DASHBOARD'] = "true"
    env['K6_WEB_DASHBOARD_PORT'] = "5665"
    env['K6_WEB_DASHBOARD_HOST'] = "0.0.0.0"

    # Clear old data
    output_logs.clear()
    if os.path.exists("summary.html"):
        os.remove("summary.html")
    if os.path.exists("summary.json"):
        os.remove("summary.json")
    if os.path.exists("dashboard.html"):
        os.remove("dashboard.html")
    
    cmd = [k6_bin, "run", "script.js"]
    
    # Start subprocess
    current_process = subprocess.Popen(
        cmd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True
    )
    
    def read_output(proc):
        for line in iter(proc.stdout.readline, ''):
            output_logs.append(line)
        proc.stdout.close()
        proc.wait() # wait for k6 process to natively exit
        
        # Test finished, wait for HTML generation
        import time
        for _ in range(10): # give up to 10s for the beautiful HTML wrapper to complete
            if os.path.exists("summary.html"):
                send_report_email()
                send_google_chat_notification()
                break
            time.sleep(1)
            
    threading.Thread(target=read_output, args=(current_process,), daemon=True).start()

    return jsonify({"status": "success", "message": "Load test launched successfully!"})

@app.route('/api/stop', methods=['POST'])
def stop_k6():
    global current_process
    if current_process and current_process.poll() is None:
        # Use SIGINT to allow graceful shutdown
        current_process.send_signal(signal.SIGINT)
        return jsonify({"status": "success", "message": "Sent stop signal to the K6 test."})
    return jsonify({"status": "idle", "message": "No test is currently running."})

@app.route('/api/status', methods=['GET'])
def get_status():
    global current_process, output_logs
    
    is_running = current_process is not None and current_process.poll() is None
    
    # Provide the last 150 log lines to the frontend
    logs = output_logs[-150:] if len(output_logs) > 150 else output_logs
    
    return jsonify({
        "running": is_running,
        "logs": "".join(logs),
        "report_ready": os.path.exists("summary.html")
    })

@app.route('/api/report', methods=['GET'])
def download_report():
    report_path = "summary.html"
    if os.path.exists(report_path):
        return send_file(report_path, as_attachment=True, download_name="Qubetics_LoadTest_Report.html")
    else:
        return "Report not generated yet. Please run a test first.", 404

@app.route('/api/view_report', methods=['GET'])
def view_report_inline():
    if os.path.exists("dashboard.html"):
        return send_file("dashboard.html")
    return "Dashboard report not generated yet.", 404

if __name__ == '__main__':
    # Start web server
    app.run(host='0.0.0.0', port=5000, debug=True)
