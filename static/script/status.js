const uptimeDisplay = document.getElementById('uptime');
const initialSeconds = Number(uptimeDisplay.dataset.seconds);
const responseStart = performance.getEntriesByType('navigation')[0]?.responseStart ?? performance.now();

function updateUptime() {
    const elapsed = Math.floor((performance.now() - responseStart) / 1000);
    const uptime = initialSeconds + elapsed;
    const days = Math.floor(uptime / 86400);
    const hours = Math.floor(uptime / 3600) % 24;
    const minutes = Math.floor(uptime / 60) % 60;
    const seconds = uptime % 60;
    uptimeDisplay.textContent = [
        days && `${days}일`,
        hours && `${hours}시간`,
        minutes && `${minutes}분`,
        seconds && `${seconds}초`
    ].filter(Boolean).join(' ') || '0초';
}

updateUptime();
setInterval(updateUptime, 1000);
