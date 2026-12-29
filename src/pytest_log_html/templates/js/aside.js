const toolbar = document.querySelector(".toolbar");
const logLevel = toolbar.querySelector("#log-level-slider-input");
const logLevelValue = toolbar.querySelector("#log-level-value");
const logEntries = document.querySelectorAll(".log-entry");

const min = Number(logLevel.min);
const max = Number(logLevel.max);
const thumbRadius = parseFloat(getComputedStyle(logLevel).getPropertyValue("--slider-thumb-size")) / 2;

function applyFilters() {
    const value = Number(logLevel.value);
    const minimumLevel = 50 - value;

    logLevelValue.value = minimumLevel;
    logLevelValue.textContent = minimumLevel;

    // Position the number exactly over the thumb.
    const progress = (value - min) / (max - min);
    const availableWidth = logLevel.clientWidth - 2 * thumbRadius;
    const thumbPosition = thumbRadius + progress * availableWidth;

    logLevel.style.setProperty(
        "--slider-progress",
        `${thumbPosition / logLevel.clientWidth * 100}%`
    );
    logLevelValue.style.left = `${thumbPosition}px`;

    // Filter logs.
    logEntries.forEach(entry => {
        entry.hidden = Number(entry.dataset.level) < minimumLevel;
    });
}

toolbar.addEventListener("input", applyFilters);
const resizeObserver = new ResizeObserver(applyFilters);
resizeObserver.observe(logLevel);

applyFilters();