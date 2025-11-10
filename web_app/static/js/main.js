document.addEventListener('DOMContentLoaded', () => {
    const orderForm = document.getElementById('orderForm');
    const phoneInput = document.getElementById('phoneInput');
    const messageDiv = document.getElementById('message');

    orderForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        messageDiv.textContent = '';
        messageDiv.className = '';

        const response = await fetch('/submit-order', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ phone: phoneInput.value.trim() }),
        });

        const result = await response.json();
        messageDiv.textContent = result.message;
        messageDiv.className = result.status === 'success' ? 'success' : 'error';
        if (result.status === 'success') phoneInput.value = '';
    });
});
