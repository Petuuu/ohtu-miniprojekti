document.querySelectorAll(".range-slider").forEach((root) => {
    const track     = root.querySelector(".range-slider__track");
    const fill      = root.querySelector(".range-slider__fill");
    const minSlider = root.querySelector('[data-role="min"]');
    const maxSlider = root.querySelector('[data-role="max"]');
    const minField  = document.getElementById(root.dataset.minInput);
    const maxField  = document.getElementById(root.dataset.maxInput);
    const isLetter  = root.dataset.format === "letter";

    const low  = Number(minSlider.min);
    const high = Number(minSlider.max);

    const parse = (text) => {
        const trimmed = text.trim();
        if (!trimmed) return null;
        const raw = isLetter ? trimmed.toUpperCase().charCodeAt(0) : Number(trimmed);
        if (!Number.isFinite(raw)) return null;
        return Math.min(high, Math.max(low, raw));
    };
    const format = (value) => (isLetter ? String.fromCharCode(value) : String(value));

    function render() {
        const min  = Number(minSlider.value);
        const max  = Number(maxSlider.value);
        const span = high - low || 1;
        fill.style.left  = `${((min - low) / span) * 100}%`;
        fill.style.right = `${100 - ((max - low) / span) * 100}%`;
        minSlider.style.zIndex = min >= max ? 3 : 1;
        maxSlider.style.zIndex = min >= max ? 1 : 3;
    }

    function commit() {
        minField.value = format(Number(minSlider.value));
        maxField.value = format(Number(maxSlider.value));
        render();
    }

    function push(which) {
        if (which === "min" && Number(minSlider.value) > Number(maxSlider.value)) {
            minSlider.value = maxSlider.value;
        }
        if (which === "max" && Number(maxSlider.value) < Number(minSlider.value)) {
            maxSlider.value = minSlider.value;
        }
        commit();
    }

    minSlider.addEventListener("input", () => push("min"));
    maxSlider.addEventListener("input", () => push("max"));

    function pull() {
        const min = parse(minField.value);
        const max = parse(maxField.value);
        if (min !== null) minSlider.value = min;
        if (max !== null) maxSlider.value = max;
        render();
    }

    [minField, maxField].forEach((field) => field.addEventListener("input", pull));

    minField.addEventListener("change", () => {
        const max = parse(maxField.value);
        if (max !== null && parse(minField.value) > max) minField.value = format(max);
        pull();
    });
    maxField.addEventListener("change", () => {
        const min = parse(minField.value);
        if (min !== null && parse(maxField.value) < min) maxField.value = format(min);
        pull();
    });

    let dragging = null;

    const valueAt = (clientX) => {
        const rect = track.getBoundingClientRect();
        const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
        return Math.round(low + ratio * (high - low));
    };

    function applyDrag(value) {
        if (dragging === minSlider) {
            minSlider.value = Math.min(value, Number(maxSlider.value));
        } else {
            maxSlider.value = Math.max(value, Number(minSlider.value));
        }
        commit();
    }

    track.addEventListener("pointerdown", (event) => {
        if (event.target !== track) return;
        const value = valueAt(event.clientX);
        const min = Number(minSlider.value);
        const max = Number(maxSlider.value);
        dragging = Math.abs(value - min) <= Math.abs(value - max) ? minSlider : maxSlider;
        track.setPointerCapture(event.pointerId);
        event.preventDefault();
        applyDrag(value);
    });
    track.addEventListener("pointermove", (event) => {
        if (dragging) applyDrag(valueAt(event.clientX));
    });
    track.addEventListener("pointerup", () => { dragging = null; });
    track.addEventListener("pointercancel", () => { dragging = null; });

    root.classList.add("range-slider--ready");

    render();
});
