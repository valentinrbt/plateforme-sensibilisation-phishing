// Fonction exécutée une fois que toute la page est chargée
window.onload = function () {
    // console.log("JS is working!");
    const themeToggle = document.getElementById("themeToggle");
    
    // Si le thème précédemment enregistré dans le localStorage est "dark"
    if (localStorage.getItem("theme") === "dark") {
        document.body.classList.add("dark-mode");
        themeToggle.textContent = "☀️";
    }

    themeToggle.addEventListener("click", () => {
        document.body.classList.toggle("dark-mode");
        const isDark = document.body.classList.contains("dark-mode");

        // Met à jour l’icône du bouton selon le thème actif
        themeToggle.textContent = isDark ? "☀️" : "🌙";

        localStorage.setItem("theme", isDark ? "dark" : "light");
    });

};

// Fonction pour ajuster les liens internes lors de l'ouverture du fichier localement
(function adjustLinksForLocalUse() {
    if (window.location.protocol === "file:") {
        const links = document.querySelectorAll("a[href^='/']");
        const currentPath = window.location.pathname;
        const isInTemplates = currentPath.includes("/templates/");
        const prefix = isInTemplates ? "../" : "";

        links.forEach(link => {
            const href = link.getAttribute("href");
            if (href === "/") {
                link.setAttribute("href", prefix + "index.html");
            } else if (href.startsWith("/templates/")) {
                link.setAttribute("href", prefix + href.slice(1));
            } else {
                link.setAttribute("href", prefix + href.slice(1));
            }
        });
    }
})();
