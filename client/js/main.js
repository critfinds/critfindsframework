function runTool() {
    const tool = document.getElementById('toolSelect').value;
    const target = document.getElementById('targetInput').value;
    const outputDiv = document.getElementById('output');
    outputDiv.innerText = `[*] Executing ${tool} on ${target}...`;
    
    fetch('/api/run_tool', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tool, target })
    })
    .then(response => response.json())
    .then(data => {
        outputDiv.innerText = data.output || data.error;
        setTimeout(() => location.reload(), 1000);
    })
    .catch(error => {
        outputDiv.innerText = `[!] Error: ${error}`;
    });
}

document.getElementById('filterInput').addEventListener('input', function() {
    const filter = this.value.toLowerCase();
    const rows = document.querySelectorAll('#resultsTable tr');
    rows.forEach(row => {
        const tool = row.cells[1].innerText.toLowerCase();
        const target = row.cells[2].innerText.toLowerCase();
        row.style.display = (tool.includes(filter) || target.includes(filter)) ? '' : 'none';
    });
});