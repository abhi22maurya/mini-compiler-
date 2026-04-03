document.addEventListener('DOMContentLoaded', () => {
    const runBtn = document.getElementById('runBtn');
    const editor = document.getElementById('editor');
    const tokensView = document.getElementById('tokens-view');
    const bytecodeView = document.getElementById('bytecode-view');
    const consoleView = document.getElementById('console');
    const statusInd = document.getElementById('status-indicator');

    runBtn.addEventListener('click', async () => {
        // UI Loading State
        runBtn.disabled = true;
        statusInd.innerHTML = 'Compiling...';
        statusInd.style.color = '#0099ff';
        
        tokensView.innerHTML = '';
        bytecodeView.innerHTML = '';
        consoleView.innerHTML = '<span class="text-secondary">Running pipeline...</span>\n';

        try {
            const response = await fetch('/compile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ source: editor.value })
            });
            
            const data = await response.json();

            // Populate Tokens
            if (data.tokens && data.tokens.length > 0) {
                tokensView.innerHTML = data.tokens
                    .map(t => `<div class="token-item">${t}</div>`)
                    .join('');
            }

            // Populate Bytecode
            if (data.bytecode && data.bytecode.length > 0) {
                bytecodeView.innerHTML = data.bytecode
                    .map(b => `<div class="byte-item">${b}</div>`)
                    .join('');
            }

            // Populate Output / Errors
            if (data.error) {
                consoleView.innerHTML += `<span class="error-text">${data.error}</span>`;
                statusInd.innerHTML = 'Error';
                statusInd.style.color = 'var(--error)';
            } else {
                if (data.output) {
                    consoleView.innerHTML += `<span class="success-text">${data.output.join('\n')}</span>`;
                }
                consoleView.innerHTML += '\n\n<span style="color:#00ff88">[Process Exited 0]</span>';
                statusInd.innerHTML = 'Success';
                statusInd.style.color = 'var(--accent)';
            }

        } catch (err) {
            consoleView.innerHTML += `<span class="error-text">Network/Server Error: ${err.message}</span>`;
            statusInd.innerHTML = 'Error';
            statusInd.style.color = 'var(--error)';
        } finally {
            runBtn.disabled = false;
        }
    });
});
