// This file contains JavaScript code for client-side functionality, such as form validation and AJAX requests.

document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const resultContainer = document.getElementById('resultContainer');

    uploadForm.addEventListener('submit', function(event) {
        event.preventDefault();
        const formData = new FormData(uploadForm);
        
        fetch('/cgi-bin/stego.cgi', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            displayResult(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });
    });

    function displayResult(data) {
        resultContainer.innerHTML = '';
        if (data.success) {
            const message = document.createElement('p');
            message.textContent = 'Success! Message: ' + data.message;
            resultContainer.appendChild(message);
        } else {
            const error = document.createElement('p');
            error.textContent = 'Error: ' + data.error;
            resultContainer.appendChild(error);
        }
    }

    function setupPreview(inputId) {
        const imgInput = document.getElementById(inputId);
        const preview = document.getElementById("preview");
        if (!imgInput || !preview) return;
        imgInput.addEventListener("change", function (e) {
            const f = e.target.files[0];
            if (!f) return;
            const reader = new FileReader();
            reader.onload = function (ev) {
                preview.src = ev.target.result;
                preview.style.display = "block";
            };
            reader.readAsDataURL(f);
        });
    }
    setupPreview("image");
    setupPreview("image2");
});