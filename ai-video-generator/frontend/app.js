const promptInput = document.getElementById('promptInput');
const generateBtn = document.getElementById('generateBtn');
const btnSpinner = document.getElementById('btnSpinner');
const btnText = generateBtn.querySelector('.btn-text');

const statusContainer = document.getElementById('statusContainer');
const statusText = document.getElementById('statusText');
const progressFill = document.getElementById('progressFill');

const videoContainer = document.getElementById('videoContainer');
const videoPlayer = document.getElementById('videoPlayer');
const downloadLink = document.getElementById('downloadLink');
const resetBtn = document.getElementById('resetBtn');

const API_BASE = ""; // Relative path works since we serve from FastAPI

const steps = [
    { text: "Analyzing topic...", progress: 10 },
    { text: "Writing script with Mistral AI...", progress: 25 },
    { text: "Synthesizing AI voice narration...", progress: 45 },
    { text: "Searching Pexels for stock footage...", progress: 65 },
    { text: "Editing clips & adding subtitles...", progress: 85 },
    { text: "Rendering final video...", progress: 95 }
];

let stepInterval;

async function generateVideo() {
    const prompt = promptInput.value.trim();
    if (!prompt) {
        alert("Please enter a topic prompt.");
        return;
    }

    // UI State: Loading
    setLoadingUI(true);
    startProgressAnimation();

    try {
        const response = await fetch(`${API_BASE}/generate-video`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt })
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Generation failed");
        }

        const data = await response.json();
        
        // Success
        showVideo(data.video_url);

    } catch (error) {
        console.error(error);
        alert(`Error: ${error.message}`);
        setLoadingUI(false);
    } finally {
        stopProgressAnimation();
    }
}

function setLoadingUI(isLoading) {
    promptInput.disabled = isLoading;
    generateBtn.disabled = isLoading;
    
    if (isLoading) {
        btnSpinner.classList.remove('hidden');
        btnText.textContent = "Processing...";
        statusContainer.classList.remove('hidden');
        videoContainer.classList.add('hidden');
    } else {
        btnSpinner.classList.add('hidden');
        btnText.textContent = "Generate Video";
        statusContainer.classList.add('hidden');
    }
}

function startProgressAnimation() {
    let currentStep = 0;
    statusText.textContent = steps[0].text;
    progressFill.style.width = `${steps[0].progress}%`;

    stepInterval = setInterval(() => {
        if (currentStep < steps.length - 1) {
            currentStep++;
            statusText.textContent = steps[currentStep].text;
            progressFill.style.width = `${steps[currentStep].progress}%`;
        }
    }, 8000); // Approximate timing for the backend pipeline
}

function stopProgressAnimation() {
    clearInterval(stepInterval);
}

function showVideo(url) {
    statusContainer.classList.add('hidden');
    videoContainer.classList.remove('hidden');
    
    // Add timestamp to avoid caching issues during development
    const signedUrl = `${url}?t=${Date.now()}`;
    videoPlayer.src = signedUrl;
    downloadLink.href = signedUrl;
    
    videoPlayer.load();
    videoPlayer.play();
    
    setLoadingUI(false);
}

function resetUI() {
    promptInput.value = "";
    videoContainer.classList.add('hidden');
    videoPlayer.pause();
    videoPlayer.src = "";
}

generateBtn.addEventListener('click', generateVideo);
resetBtn.addEventListener('click', resetUI);

promptInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') generateVideo();
});
