const uploadForm = document.getElementById("uploadForm"); // Récupère le formulaire d'upload par son ID
if (uploadForm) {
    uploadForm.addEventListener("submit", function (e) {
        e.preventDefault(); // Empêche le rechargement de la page lors de la soumission
        const loader = document.getElementById("loader");
        const resultText = document.getElementById("resultText");
        const logsText = document.getElementById("logsText");
        const formData = new FormData(uploadForm); // Prépare les données du formulaire pour l'envoi

        loader.style.display = "block";
        resultText.textContent = "";
        logsText.textContent = "";

        const apiUrl = window.location.origin + "/analyze";

        // Envoie la requête POST avec le fichier .eml
        fetch(apiUrl, {
            method: "POST",
            body: formData
        })
        .then(async response => {
            loader.style.display = "none";
            let text = await response.text(); // Récupère la réponse brute
            try {
                const data = JSON.parse(text);
                resultText.textContent = `Result: ${data.result}`;
                const fullLogText = `Result: ${data.result}\n${data.logs}`;
                resultText.style.fontSize = "25px"; 
                logsText.textContent = `${data.logs}`;
                logsText.style.fontSize = "20px";

                // Affiche le bouton de téléchargement des logs
                const downloadBtn = document.getElementById("downloadLogsBtn");
                downloadBtn.style.display = "inline-block";

                downloadBtn.onclick = function () {
                    // Crée un fichier texte avec les logs et déclenche le téléchargement
                    const blob = new Blob([fullLogText], { type: "text/plain" });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement("a");
                    a.href = url;
                    a.download = "logs_analyse.txt";
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    URL.revokeObjectURL(url);

                    // Désactive le bouton après téléchargement
                    downloadBtn.disabled = true;
                    downloadBtn.textContent = "The logs have been downloaded";
                };

            } catch (err) {
                resultText.textContent = "Server returned an invalid response:\n\n" + text;
            }
        })
        .catch(error => {
            loader.style.display = "none";
            console.error("Error during fetch:", error);
            resultText.textContent = "An error occurred while analyzing the email. Check console for more details.";
        });
    });
}