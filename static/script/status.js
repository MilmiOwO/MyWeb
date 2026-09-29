async function startUptimeTracker() {
    try {
        const response = await fetch('/api/uptime');
        const data = await response.json();

        const initialUptime = data.uptime;
        const fetchTimestamp = performance.now();
        const displayElement = document.getElementById('uptime');

        function updateUptime() {
            const elapsedSeconds = (performance.now() - fetchTimestamp) / 1000;
            const currentUptime = initialUptime + elapsedSeconds;
            const days = Math.floor(currentUptime / 86400);
            const hours = Math.floor((currentUptime % 86400) / 3600);
            const minutes = Math.floor((currentUptime % 3600) / 60);
            const seconds = (currentUptime % 60).toFixed(1);
            displayElement.innerText = `${days}일 ${hours}시간 ${minutes}분 ${seconds}초`;

            requestAnimationFrame(updateUptime);
        }


        requestAnimationFrame(updateUptime);

    } catch (error) {
        console.error('Unable to load uptime:', error);
        document.getElementById('uptime-display').innerText = 'Unable to load uptime.';
    }
}
startUptimeTracker();