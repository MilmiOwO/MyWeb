async function startUptimeTracker(initUptime) {
    try {
        const fetchTimestamp = performance.now();
        const displayElement = document.getElementById('uptime');

        function updateUptime() {
            const elapsedSeconds = (performance.now() - fetchTimestamp) / 1000;
            const currentUptime = initUptime + elapsedSeconds;
            const days = Math.floor(currentUptime / 86400);
            const hours = Math.floor((currentUptime % 86400) / 3600);
            const minutes = Math.floor((currentUptime % 3600) / 60);
            const seconds = Math.floor(currentUptime % 60);
            displayElement.innerText = `${days}일 ${hours}시간 ${minutes}분 ${seconds}초`;

            requestAnimationFrame(updateUptime);
        }


        requestAnimationFrame(updateUptime);

    } catch (error) {
        console.error('Unable to load uptime:', error);
        document.getElementById('uptime-display').innerText = 'Unable to load uptime.';
    }
}

async function loadStatus() {
    try {
        const response = await fetch('/api/status');
        if (!response.ok) {
            throw new Error(`Status request failed: ${response.status}`);
        }
        const data = await response.json();
        startUptimeTracker(data.uptime);
    } catch (error) {
        console.error('Unable to load status:', error);
        document.getElementById('uptime').innerText = 'Unable to load uptime.';
    }
}

loadStatus();