const button = document.getElementById("show-contact-btn");
const container = document.getElementById("contact-container");
let isVisible = false;

// Fonction qui génère dynamiquement le HTML de la section de contact
function generateContactHTML() {
    const email1 = "0000" + "@" + "etu.unicaen.fr";
    const email2 = "0000" + "@" + "etu.unicaen.fr";
    const email3 = "0000" + "@" + "etu.unicaen.fr";
    const email4 = "0000" + "@" + "etu.unicaen.fr";
    return `
        <section style="margin-top: 40px;">
            <ul style="list-style-type: none; padding: 0;">
                <li><strong>Abdallah</strong> - <a href="mailto:${email1}">${email1}</a></li>
                <li><strong>Maël</strong> - <a href="mailto:${email2}">${email2}</a></li>
                <li><strong>Valentin</strong> - <a href="mailto:${email3}">${email3}</a></li>
                <li><strong>Lyes</strong> - <a href="mailto:${email4}">${email4}</a></li>
            </ul>
        </section>
    `;
}

button.addEventListener("click", () => {
    if (!isVisible) {
        container.innerHTML = generateContactHTML();
    } else {
        container.innerHTML = "";
    }
    isVisible = !isVisible;
});
