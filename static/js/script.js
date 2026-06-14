document.addEventListener('DOMContentLoaded', () => {
    const messages = document.querySelectorAll('.message, .error');
    messages.forEach(msg => {
        setTimeout(() => {
            msg.style.display = 'none';
        }, 4000);  
    });
});




document.addEventListener('DOMContentLoaded', function() {
    const addressField = document.getElementById('id_address_text');
    const btsDisplay = document.getElementById('btsCodeDisplay');

    addressField.addEventListener('input', function() {
        const address = this.value;
        fetch(`/get-bts-code/?address=${encodeURIComponent(address)}`)
            .then(response => response.json())
            .then(data => {
                btsDisplay.innerText = data.bts_code || "N/A";
            });
    });
});
