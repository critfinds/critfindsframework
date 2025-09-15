FROM kalilinux/kali-rolling:latest

# Set GitHub token for Go modules
ARG GITHUB_TOKEN
ENV GOPRIVATE="github.com/*"

# Update and install base dependencies
RUN apt-get update && apt-get install -y \
    python3 python3-pip git curl wget golang-go \
    metasploit-framework ghidra ffuf dirsearch feroxbuster zaproxy \
    && apt-get clean

# Configure Go to use GitHub token
RUN git config --global url."https://${GITHUB_TOKEN}:x-oauth-basic@github.com/".insteadOf "https://github.com/" \
    && go env -w GOPRIVATE="github.com/*"

# Install Go-based tools with pinned versions
RUN go install github.com/OWASP/Amass/v4/cmd/amass@v4.2.0 \
    && go install github.com/projectdiscovery/httpx/cmd/httpx@v1.6.7 \
    && go install github.com/tomnomnom/assetfinder@latest \
    && go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@v2.6.6 \
    && go install github.com/lc/gau/v2/cmd/gau@v2.2.3 \
    && go install github.com/tomnomnom/waybackurls@v0.1.0 \
    && go install github.com/hahwul/dalfox/v2/cmd/dalfox@v2.9.2 \
    && mv /root/go/bin/* /usr/local/bin/

# Install Rust-based tools (RustScan)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y \
    && . $HOME/.cargo/env \
    && cargo install rustscan --version 2.3.0 \
    && mv /root/.cargo/bin/rustscan /usr/local/bin/

# Install Python-based tools via pip
RUN pip3 install cloud-enum==0.7 s3scanner==3.0.4 paramspider==1.0.0 ssrfmap==0.1.0 trufflehog==3.82.11 linkfinder==1.0.2 github-subdomains==1.2.2

# Install LinkFinder (JSFinder alias)
RUN ln -s /usr/local/bin/linkfinder /usr/local/bin/jsfinder

# Install Nuclei
RUN curl -L https://github.com/projectdiscovery/nuclei/releases/download/v3.3.4/nuclei_3.3.4_linux_amd64.tar.gz -o /tmp/nuclei.tar.gz \
    && tar -xzf /tmp/nuclei.tar.gz -C /usr/local/bin/ nuclei \
    && rm /tmp/nuclei.tar.gz

# Set up Flask app
WORKDIR /app
COPY . /app
RUN pip3 install -r requirements.txt

# Expose port and run
EXPOSE 5000
CMD ["python3", "server/app.py"]