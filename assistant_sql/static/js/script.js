let currentData = { columns: [], rows: [] };

document.addEventListener('DOMContentLoaded', () => {
    const nlForm = document.getElementById('nlForm');
    const queryInput = document.getElementById('naturalQuery');
    const sqlResult = document.getElementById('sqlResult');
    const copyBtn = document.getElementById('copySql');
    const runBtn = document.getElementById('runSql');
    const loader = document.getElementById('loader');
    const clearBtn = document.getElementById('clearBtn');
    const resultsHead = document.getElementById('resultsHead');
    const resultsBody = document.getElementById('resultsBody');
    const rowCount = document.getElementById('rowCount');
    const exportBtn = document.getElementById('exportCsv');

    nlForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = queryInput.value.trim();
        if (!question) return;
        loader.classList.remove('hidden');
        try {
            const resp = await fetch('/api/transform/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question }),
            });

            const data = await resp.json();
            if (!resp.ok) throw new Error(data.error || 'Erreur serveur');

            const sql = data.sql || '-- Aucune SQL générée --';
            sqlResult.textContent = sql;
        } catch (err) {
            sqlResult.textContent = `-- Erreur: ${err.message}`;
        } finally {
            loader.classList.add('hidden');
        }
    });

    clearBtn?.addEventListener('click', () => {
        queryInput.value = '';
        sqlResult.textContent = '-- La requête SQL apparaîtra ici --';
        resultsHead.innerHTML = '';
        resultsBody.innerHTML = '';
        rowCount.textContent = 'Aucun résultat';
        currentData = { columns: [], rows: [] };
    });

    copyBtn?.addEventListener('click', async () => {
        const txt = sqlResult.innerText.trim();
        if (!txt) return;
        try {
            await navigator.clipboard.writeText(txt);
            copyBtn.textContent = 'Copié';
        } catch {
            copyBtn.textContent = 'Erreur';
        }
        setTimeout(() => (copyBtn.textContent = 'Copier'), 1200);
    });

    runBtn?.addEventListener('click', async () => {
        const sql = sqlResult.innerText.trim();
        if (!sql || sql.startsWith('--')) return;
        rowCount.textContent = 'Chargement...';
        try {
            const resp = await fetch('/api/execute-sql/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sql }),
            });
            const data = await resp.json();
            if (!resp.ok) throw new Error(data.error || 'Erreur execution');

            const cols = data.columns || [];
            const rows = data.rows || [];
            currentData = { columns: cols, rows };

            // build head
            resultsHead.innerHTML = '';
            const headRow = document.createElement('tr');
            cols.forEach((c) => {
                const th = document.createElement('th');
                th.className = 'px-3 py-2 font-medium text-slate-600 border-b';
                th.textContent = c;
                headRow.appendChild(th);
            });
            resultsHead.appendChild(headRow);

            // build body
            resultsBody.innerHTML = '';
            rows.forEach((r) => {
                const tr = document.createElement('tr');
                r.forEach((cell) => {
                    const td = document.createElement('td');
                    td.className = 'px-3 py-2 border-b text-slate-700';
                    td.textContent = cell === null ? '' : cell;
                    tr.appendChild(td);
                });
                resultsBody.appendChild(tr);
            });

            rowCount.textContent = `${rows.length} ligne(s)`;
        } catch (err) {
            rowCount.textContent = `Erreur: ${err.message}`;
            resultsHead.innerHTML = '';
            resultsBody.innerHTML = '';
            currentData = { columns: [], rows: [] };
        }
    });

    exportBtn?.addEventListener('click', () => {
        const { columns, rows } = currentData;
        if (!columns.length) return;

        const csvRows = [];
        csvRows.push(columns.map(escapeCsv).join(','));
        rows.forEach((r) => {
            csvRows.push(r.map(escapeCsv).join(','));
        });

        const csvContent = csvRows.join('\n');
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'results.csv';
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
    });

    function escapeCsv(val) {
        if (val === null || val === undefined) return '';
        const s = String(val);
        if (s.includes(',') || s.includes('\n') || s.includes('"')) {
            return '"' + s.replace(/"/g, '""') + '"';
        }
        return s;
    }
});
