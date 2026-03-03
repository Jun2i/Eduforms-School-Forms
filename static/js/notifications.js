/**
 * Admin Notifications Polling
 * Updates the floating notification bubble with pending request count
 */
(function () {
    const bubble = document.getElementById('adminNotificationBubble');
    const badge = document.getElementById('pendingCountBadge');

    if (!bubble || !badge) return;

    function updatePendingCount() {
        console.log('Fetching pending requests count...');
        fetch('/api/pending-count/')
            .then(response => {
                if (!response.ok) {
                    if (response.status === 403) {
                        // User is not staff or not logged in, hide bubble
                        bubble.style.display = 'none';
                        return null;
                    }
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                if (!data) return;

                const count = data.count;
                console.log('Pending count:', count);

                if (count > 0) {
                    badge.textContent = count > 99 ? '99+' : count;
                    bubble.style.display = 'flex';

                    // Add a little pop animation when count changes
                    if (badge.dataset.lastCount !== count.toString()) {
                        bubble.classList.remove('pop-animation');
                        void bubble.offsetWidth; // trigger reflow
                        bubble.classList.add('pop-animation');
                        badge.dataset.lastCount = count;
                    }
                } else {
                    bubble.style.display = 'none';
                    badge.dataset.lastCount = '0';
                }
            })
            .catch(error => {
                console.error('Error fetching pending count:', error);
            });
    }

    // Initial fetch
    updatePendingCount();

    // Poll every 10 seconds
    setInterval(updatePendingCount, 10000);
})();
