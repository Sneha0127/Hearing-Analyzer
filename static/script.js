const frequencies = [20,40,60,80,100,150,200,250];
let leftEarResults = {};
let rightEarResults = {};
let storedRecommendations = []; 

//  play sound
async function playSound(frequency, ear) {
    const response = await fetch('/play_sound', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ frequency, ear })
    });

    const data = await response.json();
    console.log(data);
}

//  start the test for a given ear
async function startTest(ear) {
    for (let freq of frequencies) {
        await playSound(freq, ear);

        let heard = confirm(`Did you hear the ${freq} Hz tone in your ${ear} ear?`);
        if (ear === 'left') {
            leftEarResults[freq] = heard ? 1 : 0;
        } else {
            rightEarResults[freq] = heard ? 1 : 0;
        }
    }
    alert(`${ear.charAt(0).toUpperCase() + ear.slice(1)} ear test complete.`);
}

//  submit results 
async function submitResults() {
    const response = await fetch("/submit_results", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ leftEar: leftEarResults, rightEar: rightEarResults })
    });

    const data = await response.json();
    
    // Store recommendations 
    storedRecommendations = data.recommendations;
    
    alert("Results submitted successfully. Click 'Show Results' to view recommendations.");
}

//  show recommendations 
function showResults() {
    const recommendationsDiv = document.getElementById("recommendations");

    if (storedRecommendations.length > 0) {
        recommendationsDiv.innerHTML = `
            <h3>Recommendations:</h3>
            <p>${storedRecommendations.join("<br>")}</p>
        `;
    } else {
        recommendationsDiv.innerHTML = "<p>No recommendations needed.</p>";
    }
}

//  show the plot 
function showPlot() {
    document.getElementById("plotImage").src = "/plot?" + new Date().getTime(); //Prevent caching
    document.getElementById("plotImage").style.display = "block"; //Show the image
}

// reset the test results
function resetTest() {
    leftEarResults = {};
    rightEarResults = {};
    storedRecommendations = []; 

    document.getElementById("recommendations").innerHTML = ""; 
    document.getElementById("plotImage").style.display = "none"; 

    alert("Test has been reset.");
}

//  event listeners
document.getElementById("submitResults").addEventListener("click", submitResults);
document.getElementById("showResults").addEventListener("click", showResults);
document.getElementById("plotButton").addEventListener("click", showPlot);
document.getElementById("resetButton").addEventListener("click", resetTest);
