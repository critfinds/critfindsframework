from flask import Flask, render_template, request, jsonify
import subprocess
import re
import sqlite3
from datetime import datetime
import os

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Initialize SQLite database
def init_db():
    os.makedirs('../database', exist_ok=True)
    with sqlite3.connect('../database/results.db') as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS results
                       (id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tool TEXT NOT NULL,
                        target TEXT NOT NULL,
                        output TEXT NOT NULL,
                        timestamp TEXT NOT NULL)''')
        conn.commit()

init_db()

# Helper to get tool path
def get_tool_path(tool):
    tool_paths = {
        'amass': '/usr/local/bin/amass',
        'httpx': '/usr/local/bin/httpx',
        'assetfinder': '/usr/local/bin/assetfinder',
        'subfinder': '/usr/local/bin/subfinder',
        'metasploit': '/usr/bin/msfconsole',
        'rustscan': '/usr/local/bin/rustscan',
        'github-subdomains': '/usr/local/bin/github-subdomains',
        'cloud_enum': '/usr/local/bin/cloud_enum',
        'ssrfmap': '/usr/local/bin/ssrfmap',
        's3scanner': '/usr/local/bin/s3scanner',
        'nuclei': '/usr/local/bin/nuclei',
        'owasp_zap': '/usr/bin/zap.sh',
        'ghidra': '/usr/bin/ghidra_analyzeHeadless',
        'ffuf': '/usr/bin/ffuf',
        'dirsearch': '/usr/bin/dirsearch',
        'feroxbuster': '/usr/bin/feroxbuster',
        'paramspider': '/usr/local/bin/paramspider',
        'jsfinder': '/usr/local/bin/jsfinder',
        'trufflehog': '/usr/local/bin/trufflehog',
        'gau': '/usr/local/bin/gau',
        'waybackurls': '/usr/local/bin/waybackurls',
        'dalfox': '/usr/local/bin/dalfox'
    }
    return tool_paths.get(tool, tool)

@app.route('/', methods=['GET', 'POST'])
def dashboard():
    output = ""
    if request.method == 'POST':
        tool = request.form.get('tool')
        target = request.form.get('target', '').strip()
        if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9\.-]{0,253}[a-zA-Z0-9]$', target):
            output = "Invalid target: Use domain (e.g., example.com) or IP"
        else:
            try:
                tool_path = get_tool_path(tool)
                cmd = None
                timeout = 60
                if tool == 'amass':
                    cmd = [tool_path, 'enum', '-d', target]
                    timeout = 300
                elif tool == 'httpx':
                    cmd = [tool_path, target]
                elif tool == 'assetfinder':
                    cmd = [tool_path, '--subs-only', target]
                elif tool == 'subfinder':
                    cmd = [tool_path, '-d', target]
                elif tool == 'metasploit':
                    cmd = [tool_path, '-q', '-x', f'db_nmap {target}; exit']
                    timeout = 120
                elif tool == 'rustscan':
                    cmd = [tool_path, '-a', target, '--ulimit', '5000']
                elif tool == 'github-subdomains':
                    cmd = [tool_path, '-d', target]
                elif tool == 'cloud_enum':
                    cmd = [tool_path, '-k', target]
                elif tool == 'ssrfmap':
                    cmd = [tool_path, '-u', target]
                elif tool == 's3scanner':
                    cmd = [tool_path, 'scan', '--bucket', target]
                elif tool == 'nuclei':
                    cmd = [tool_path, '-u', target]
                elif tool == 'owasp_zap':
                    cmd = [tool_path, '-cmd', '-quickurl', target, '-quickout', '/tmp/zap_out.xml']
                    timeout = 120
                elif tool == 'ghidra':
                    cmd = [tool_path, '/tmp', 'temp_project', '-import', target]
                    timeout = 120
                elif tool == 'ffuf':
                    cmd = [tool_path, '-u', f'http://{target}/FUZZ', '-w', '/app/wordlists/common.txt']
                elif tool == 'dirsearch':
                    cmd = [tool_path, '-u', target, '-e', '*']
                elif tool == 'feroxbuster':
                    cmd = [tool_path, '-u', target]
                elif tool == 'paramspider':
                    cmd = [tool_path, '-d', target]
                elif tool == 'jsfinder':
                    cmd = [tool_path, '-u', f'http://{target}']
                elif tool == 'trufflehog':
                    cmd = [tool_path, f'http://{target}']
                elif tool == 'gau':
                    cmd = [tool_path, target]
                elif tool == 'waybackurls':
                    cmd = [tool_path, target]
                elif tool == 'dalfox':
                    cmd = [tool_path, 'url', target]
                
                if cmd:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
                    output = result.stdout + result.stderr
                    with sqlite3.connect('../database/results.db') as conn:
                        conn.execute('INSERT INTO results (tool, target, output, timestamp) VALUES (?, ?, ?, ?)',
                                    (tool, target, output, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                        conn.commit()
                else:
                    output = "Tool not supported"
            except subprocess.TimeoutExpired:
                output = f"Tool {tool} timed out"
            except Exception as e:
                output = f"Error running {tool}: {str(e)}"
    
    with sqlite3.connect('../database/results.db') as conn:
        results = conn.execute('SELECT * FROM results ORDER BY timestamp DESC LIMIT 10').fetchall()
    
    return render_template('dashboard.html', output=output, results=results)

@app.route('/api/run_tool', methods=['POST'])
def run_tool():
    data = request.get_json()
    tool = data.get('tool')
    target = data.get('target', '').strip()
    if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9\.-]{0,253}[a-zA-Z0-9]$', target):
        return jsonify({'error': 'Invalid target'}), 400
    
    try:
        tool_path = get_tool_path(tool)
        cmd_map = {
            'amass': [tool_path, 'enum', '-d', target],
            'httpx': [tool_path, target],
            'assetfinder': [tool_path, '--subs-only', target],
            'subfinder': [tool_path, '-d', target],
            'metasploit': [tool_path, '-q', '-x', f'db_nmap {target}; exit'],
            'rustscan': [tool_path, '-a', target, '--ulimit', '5000'],
            'github-subdomains': [tool_path, '-d', target],
            'cloud_enum': [tool_path, '-k', target],
            'ssrfmap': [tool_path, '-u', target],
            's3scanner': [tool_path, 'scan', '--bucket', target],
            'nuclei': [tool_path, '-u', target],
            'owasp_zap': [tool_path, '-cmd', '-quickurl', target, '-quickout', '/tmp/zap_out.xml'],
            'ghidra': [tool_path, '/tmp', 'temp_project', '-import', target],
            'ffuf': [tool_path, '-u', f'http://{target}/FUZZ', '-w', '/app/wordlists/common.txt'],
            'dirsearch': [tool_path, '-u', target, '-e', '*'],
            'feroxbuster': [tool_path, '-u', target],
            'paramspider': [tool_path, '-d', target],
            'jsfinder': [tool_path, '-u', f'http://{target}'],
            'trufflehog': [tool_path, f'http://{target}'],
            'gau': [tool_path, target],
            'waybackurls': [tool_path, target],
            'dalfox': [tool_path, 'url', target]
        }
        cmd = cmd_map.get(tool)
        if not cmd:
            return jsonify({'error': 'Tool not supported'}), 400
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        output = result.stdout + result.stderr
        with sqlite3.connect('../database/results.db') as conn:
            conn.execute('INSERT INTO results (tool, target, output, timestamp) VALUES (?, ?, ?, ?)',
                        (tool, target, output, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            conn.commit()
        return jsonify({'output': output})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)