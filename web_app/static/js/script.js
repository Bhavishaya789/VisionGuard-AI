const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const previewContainer = document.getElementById('preview-container');
const previewImage = document.getElementById('preview-image');
const predictBtn = document.getElementById('predict-btn');
const loading = document.getElementById('loading');
const resultContainer = document.getElementById('result-container');
const resultClass = document.getElementById('result-class');
const confidenceBar = document.getElementById('confidence-bar');
const confidenceValue = document.getElementById('confidence-value');

// Camera elements
const cameraBtn = document.getElementById('camera-btn');
const cameraContainer = document.getElementById('camera-container');
const cameraVideo = document.getElementById('camera-video');
const captureBtn = document.getElementById('capture-btn');
const closeCameraBtn = document.getElementById('close-camera-btn');
const cameraCanvas = document.getElementById('camera-canvas');
const infoNavBtn = document.getElementById('info-nav-btn');
const infoCenter = document.getElementById('info-center');
const closeInfoBtn = document.getElementById('close-info-btn');
const diseaseCardsContainer = document.getElementById('disease-cards-container');
const mainContent = [dropZone, previewContainer, resultContainer, loading, cameraContainer];
let stream = null;

let currentFile = null;

// Drag and drop handlers
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    if (e.dataTransfer.files.length) {
        handleFile(e.dataTransfer.files[0]);
    }
});

// Click to upload
dropZone.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
        handleFile(e.target.files[0]);
    }
});

// Camera Event Listeners
cameraBtn.addEventListener('click', (e) => {
    e.stopPropagation(); // Prevent dropZone click
    startCamera();
});

captureBtn.addEventListener('click', () => {
    const context = cameraCanvas.getContext('2d');
    cameraCanvas.width = cameraVideo.videoWidth;
    cameraCanvas.height = cameraVideo.videoHeight;
    context.drawImage(cameraVideo, 0, 0, cameraCanvas.width, cameraCanvas.height);

    cameraCanvas.toBlob((blob) => {
        // Create a file from the blob
        const file = new File([blob], "camera_capture.jpg", { type: "image/jpeg" });
        handleFile(file);
        stopCamera();
    }, 'image/jpeg');
});

closeCameraBtn.addEventListener('click', () => {
    stopCamera();
});

// Info Center Event Listeners
infoNavBtn.addEventListener('click', (e) => {
    e.preventDefault();
    showInfoCenter();
});

closeInfoBtn.addEventListener('click', () => {
    hideInfoCenter();
});

const diseaseData = [
    {
        name: "Normal / Healthy",
        icon: "fa-eye",
        color: "#00b09b",
        symptoms: "Clear vision, no distortions, no pain, normal light sensitivity.",
        effects: "Optimal visual performance, high quality of life, efficient communication.",
        recommendation: "Maintain the 20-20-20 rule and schedule routine exams every 1-2 years."
    },
    {
        name: "Cataract",
        icon: "fa-low-vision",
        color: "#ff416c",
        symptoms: "Clouded/blurred vision, night blindness, light sensitivity, seeing 'halos'.",
        effects: "Progressive vision loss, increased accident risk, potential blindness if untreated.",
        recommendation: "Consult a surgeon for lens staging. Phacoemulsification surgery is the standard."
    },
    {
        name: "Glaucoma",
        icon: "fa-pills",
        color: "#ff416c",
        symptoms: "Patchy blind spots, tunnel vision, severe headaches, eye pain, nausea.",
        effects: "Irreversible optic nerve damage, total blindness if ocular pressure is not managed.",
        recommendation: "CRITICAL ALERT. Immediate optic nerve evaluation required to arrest further loss."
    },
    {
        name: "Retinal Disease",
        icon: "fa-microscope",
        color: "#ff416c",
        symptoms: "Floaters, distorted/wavy vision, dark spots in center vision, night difficulty.",
        effects: "Irreversible central vision loss, risk of retinal detachment, loss of reading ability.",
        recommendation: "Urgent OCT scan recommended. Direct referral to a Vitreo-Retinal specialist."
    }
];

function showInfoCenter() {
    mainContent.forEach(el => el.style.display = 'none');
    document.getElementById('recent-scans-container').style.display = 'none';
    infoCenter.style.display = 'block';
    renderDiseaseCards();
}

function hideInfoCenter() {
    infoCenter.style.display = 'none';
    document.getElementById('recent-scans-container').style.display = 'block';
    if (currentFile) {
        previewContainer.style.display = 'block';
    } else {
        dropZone.style.display = 'block';
    }
}

function renderDiseaseCards() {
    diseaseCardsContainer.innerHTML = '';
    diseaseData.forEach(disease => {
        const card = document.createElement('div');
        card.className = 'disease-card';
        card.innerHTML = `
            <div class="disease-card-header">
                <i class="fas ${disease.icon}" style="color: ${disease.color}"></i>
                <h3>${disease.name}</h3>
            </div>
            <div class="disease-card-body">
                <div class="disease-card-section">
                    <strong>Common Symptoms</strong>
                    <p>${disease.symptoms}</p>
                </div>
                <div class="disease-card-section">
                    <strong>Medical Effects</strong>
                    <p>${disease.effects}</p>
                </div>
                <div class="recommendation-box">
                    <i class="fas fa-info-circle" style="margin-right: 5px; color: ${disease.color}"></i>
                    ${disease.recommendation}
                </div>
            </div>
        `;
        diseaseCardsContainer.appendChild(card);
    });
}

async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        cameraVideo.srcObject = stream;
        cameraVideo.play();

        dropZone.style.display = 'none';
        cameraContainer.style.display = 'block';
        previewContainer.style.display = 'none';
        resultContainer.style.display = 'none';
    } catch (err) {
        console.error("Error accessing camera: ", err);
        alert("Could not access camera. Please ensure you have granted permission.");
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    cameraVideo.srcObject = null;
    cameraContainer.style.display = 'none';

    // Resume UI state
    if (currentFile) {
        previewContainer.style.display = 'block';
    } else {
        dropZone.style.display = 'block';
    }
}

function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        alert('Please upload an image file.');
        return;
    }
    currentFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        previewContainer.style.display = 'block';
        dropZone.style.display = 'none';
        resultContainer.style.display = 'none';
    };
    reader.readAsDataURL(file);
}

// Predict button
predictBtn.addEventListener('click', async () => {
    if (!currentFile) return;

    // UI updates
    predictBtn.disabled = true;
    loading.style.display = 'block';
    resultContainer.style.display = 'none';

    try {
        const formData = new FormData();
        formData.append('file', currentFile);

        const response = await fetch('/predict', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showResult(data);
        } else {
            alert('Error: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during verification.');
    } finally {
        loading.style.display = 'none';
        predictBtn.disabled = false;
    }
});

function showResult(data) {
    resultClass.textContent = data.class;

    // Convert confidence string (e.g., "95.5%") to number for width
    const confPercent = data.confidence;
    confidenceValue.textContent = confPercent;

    // Animation for bar
    setTimeout(() => {
        confidenceBar.style.width = confPercent;
    }, 100);

    // Diagnosis Details Logic
    const diagnosisInfo = document.getElementById('diagnosis-info');
    let infoText = "";

    // Customize text based on result
    if (data.class.toLowerCase().includes('normal')) {
        resultClass.style.color = '#00b09b';
        infoText = "### Optimal Ocular Health\n" +
            "**Symptoms:** Clear vision, no distortions, no pain.\n" +
            "**Effects:** Optimal visual performance and quality of life.\n" +
            "**Recommendation:** Your retina scan appears healthy. Maintain the 20-20-20 rule and schedule routine exams every 1-2 years.";
    } else if (data.class.toLowerCase().includes('cataract')) {
        resultClass.style.color = '#ff416c';
        infoText = "### Cataract Detected\n" +
            "**Symptoms:** Clouded/blurred vision, night blindness, light sensitivity, seeing halos.\n" +
            "**Effects:** Progressive vision loss, increased accident risk, potential blindness if untreated.\n" +
            "**Recommendation:** Consult a surgeon for lens staging. Phacoemulsification surgery is the standard for restoration.";
    } else if (data.class.toLowerCase().includes('glaucoma')) {
        resultClass.style.color = '#ff416c';
        infoText = "### Glaucoma Detected\n" +
            "**Symptoms:** Patchy blind spots, tunnel vision, severe headaches, eye pain, nausea.\n" +
            "**Effects:** Irreversible optic nerve damage, total blindness if ocular pressure is not managed.\n" +
            "**Recommendation:** CRITICAL ALERT. Immediate optic nerve evaluation required to arrest further vision loss.";
    } else if (data.class.toLowerCase().includes('retina')) {
        resultClass.style.color = '#ff416c';
        infoText = "### Retinal Disease Detected\n" +
            "**Symptoms:** Floaters, distorted/wavy vision, dark spots in center vision, night difficulty.\n" +
            "**Effects:** Irreversible central vision loss, risk of retinal detachment, loss of reading ability.\n" +
            "**Recommendation:** Urgent OCT scan recommended. Direct referral to a Vitreo-Retinal professional is advised.";
    } else {
        resultClass.style.color = '#ffab00'; // Warning
        infoText = "**The result is inconclusive.**\n" +
            "The automated scan detected irregularities that don't fit the standard profiles or the image quality was low.\n" +
            "**Recommendation:** Please retry with better lighting or consult an eye specialist for a manual scan.";
    }

    // Render text with Markdown-style formatting
    diagnosisInfo.innerHTML = infoText
        .replace(/^### (.*$)/gim, '<h3 style="color: white; margin-bottom: 10px;">$1</h3>')
        .replace(/\*\*(.*?)\*\*/g, '<strong style="color: var(--secondary-color);">$1</strong>')
        .replace(/\n/g, '<br>');

    resultContainer.style.display = 'block';

    // Refresh History from Server
    loadHistory();
}

function resetApp() {
    currentFile = null;
    fileInput.value = '';
    previewContainer.style.display = 'none';
    dropZone.style.display = 'block';
    resultContainer.style.display = 'none';
    confidenceBar.style.width = '0%';
}

/* --- History Feature --- */
const MAX_HISTORY = 5;
const recentScansList = document.getElementById('scans-list');

async function loadHistory() {
    try {
        const response = await fetch('/history');
        if (response.ok) {
            const history = await response.json();
            renderHistory(history);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function renderHistory(history) {
    if (history.length === 0) {
        recentScansList.innerHTML = '<div style="text-align: center; color: var(--text-muted); padding: 20px;">No recent scans</div>';
        return;
    }

    recentScansList.innerHTML = '';
    history.forEach(scan => {
        const disease = scan.disease || scan.label;
        const confidence = scan.confidence;
        const timestamp = scan.timestamp || scan.date;
        
        const isNormal = disease.toLowerCase().includes('normal');
        const iconClass = isNormal ? 'normal' : 'warning';
        const icon = isNormal ? 'fa-check' : 'fa-exclamation-triangle';

        const item = document.createElement('div');
        item.className = 'scan-item';
        item.innerHTML = `
            <div class="scan-icon ${iconClass}">
                <i class="fas ${icon}"></i>
            </div>
            <div class="scan-details">
                <div class="scan-title">${disease}</div>
                <div class="scan-date">${timestamp}</div>
            </div>
            <div class="scan-confidence">${confidence}</div>
        `;
        recentScansList.appendChild(item);
    });
}

// Initialize history on load
document.addEventListener('DOMContentLoaded', loadHistory);
