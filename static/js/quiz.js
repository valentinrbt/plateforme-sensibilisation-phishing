let currentQuestion = 0;
let score = 0; // Score du joueur
const totalQuestions = document.querySelectorAll("#quiz .question").length; // Nombre total de questions dans le quiz

function answer(button, isCorrect) {
    // Empêche de répondre plusieurs fois à la même question
    const buttons = button.parentElement.querySelectorAll('button');
    buttons.forEach(btn => btn.disabled = true);

    if (isCorrect) {
        button.classList.add("correct");
        score++;
    } else {
        button.classList.add("wrong");
    }

    currentQuestion++; // Passe à la question suivante
    if (currentQuestion === totalQuestions) {
        document.getElementById("result").textContent = `Quiz complete! Your score: ${score}/${totalQuestions}`;
        document.getElementById("restartBtn").style.display = "inline-block";
    }
}

// Fonction pour réinitialiser le quiz
function restartQuiz() {
    currentQuestion = 0;
    score = 0;
    document.getElementById("result").textContent = "";
    document.getElementById("restartBtn").style.display = "none";

    // Réactive tous les boutons de réponse et retire les styles de correction
    const allButtons = document.querySelectorAll("#quiz .question button");
    allButtons.forEach(button => {
        button.disabled = false;
        button.classList.remove("correct", "wrong");
    });

    // Fait défiler la page vers le haut après un court délai
    setTimeout(() => {
        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    }, 100);
}