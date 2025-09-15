Crit Finds Bug Bounty Framework

A Dockerized Flask web app with a red-and-black hacker-themed GUI, integrating 22 bug bounty tools, SQLite database, and JavaScript interactivity.

Features





GUI: Red/black cyberpunk theme, Bootstrap-based, with async tool execution.



Tools: Amass, HTTPX, Assetfinder, Subfinder, Metasploit, RustScan, GitHub Subdomains, Cloud Enum, SSRFmap, S3Scanner, Nuclei, OWASP ZAP, Ghidra, FFUF, Dirsearch, Feroxbuster, ParamSpider, JSFinder, TruffleHog, GAU, Waybackurls, Dalfox.



Database: SQLite (database/results.db) stores tool runs.



Client-Server: Separated client (client/js/main.js) and server (server/app.py).

Prerequisites





Docker and Docker Compose (docker.com).



Logo image in static/logo.png.



GitHub API token for github-subdomains and Go module access.

Project Structure

critfinds-framwork/
├── Dockerfile
├── docker-compose.yml
├── README.md
├── server/
│   └── app.py
├── client/
│   └── js/
│       └── main.js
├── database/
│   └── results.db (generated)
├── requirements.txt
├── templates/
│   └── dashboard.html
├── static/
│   └── logo.png
├── tools/
├── wordlists/
│   └── common.txt

Setup





Create Directory:

cd critfinds-framwork



Set GitHub Token: Create .env:

echo "GITHUB_TOKEN=your_token" > .env

Generate a GitHub Personal Access Token at github.com/settings/tokens with repo and read:packages scopes.



Verify Files: Ensure Dockerfile, docker-compose.yml, server/app.py, client/js/main.js, templates/dashboard.html, requirements.txt, wordlists/common.txt, static/logo.png exist.



Build and Run:

docker-compose up --build

Builds image (~5-10 min) and starts container.



Access: Visit http://localhost:5000.

Usage





Run Tools: Select a tool, enter a target (e.g., example.com), click "Execute".



View Logs: Filterable table shows last 10 runs.



Database: Query database/results.db with sqlite3 database/results.db "SELECT * FROM results;".

Tools





Amass: amass enum -d <target>



HTTPX: httpx <target>



Assetfinder: assetfinder --subs-only <target>



Subfinder: subfinder -d <target>



Metasploit: msfconsole -q -x "db_nmap <target>"



RustScan: rustscan -a <target> --ulimit 5000



GitHub Subdomains: github-subdomains -d <target>



Cloud Enum: cloud_enum -k <target>



SSRFmap: ssrfmap -u <target>



S3Scanner: s3scanner scan --bucket <target>



Nuclei: nuclei -u <target>



OWASP ZAP: zap.sh -cmd -quickurl <target>



Ghidra: ghidra_analyzeHeadless /tmp temp_project -import <target>



FFUF: ffuf -u http://<target>/FUZZ -w /app/wordlists/common.txt



Dirsearch: dirsearch -u <target> -e *



Feroxbuster: feroxbuster -u <target>



ParamSpider: paramspider -d <target>



JSFinder: jsfinder -u http://<target>



TruffleHog: trufflehog http://<target>



GAU: gau <target>



Waybackurls: waybackurls <target>



Dalfox: dalfox url <target>

Troubleshooting





GitHub Token Error:





Ensure .env has a valid GITHUB_TOKEN.



Regenerate token if expired or invalid.



Build Fails:





Run docker-compose build and check logs.



Verify tools/ contents: ls -la tools/.



Database: Ensure database/results.db is writable (chmod 666 database/results.db).



Port Conflict: Edit docker-compose.yml (e.g., 8080:5000).

License

MIT License. Secure before public use.