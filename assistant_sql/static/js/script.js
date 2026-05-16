document.addEventListener("DOMContentLoaded", () => {
    const queryInput = document.getElementById("naturalQuery");
    const sqlResult = document.getElementById("sqlResult");
    const copyButton = document.querySelector("[data-copy-sql]");
    const clearButton = document.querySelector("[data-clear-query]");

    document.querySelectorAll("[data-example]").forEach((button) => {
        button.addEventListener("click", () => {
            queryInput.value = button.dataset.example;
            queryInput.focus();
        });
    });

    clearButton?.addEventListener("click", () => {
        queryInput.value = "";
        queryInput.focus();
    });

    copyButton?.addEventListener("click", async () => {
        const sql = sqlResult?.innerText.trim();

        if (!sql || sql.startsWith("--")) {
            copyButton.textContent = "Rien a copier";
            setTimeout(() => {
                copyButton.textContent = "Copier";
            }, 1400);
            return;
        }

        try {
            await navigator.clipboard.writeText(sql);
            copyButton.textContent = "Copie";
        } catch {
            copyButton.textContent = "Erreur";
        }

        setTimeout(() => {
            copyButton.textContent = "Copier";
        }, 1400);
    });
});
const form = document.querySelector(".query-form");

const loader = document.getElementById("loader");

form.addEventListener("submit", () => {

    loader.style.display = "flex";

});
