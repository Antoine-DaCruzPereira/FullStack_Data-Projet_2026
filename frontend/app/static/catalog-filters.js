(() => {
  const range = document.querySelector("#catalog-price-range");
  if (!range) return;

  const maximum = Number(range.dataset.priceMax);
  if (!Number.isFinite(maximum) || maximum <= 0) return;

  const minimumNumber = document.querySelector("#prix_min");
  const maximumNumber = document.querySelector("#prix_max");
  const minimumSlider = document.querySelector("#prix_min_slider");
  const maximumSlider = document.querySelector("#prix_max_slider");
  const selectedTrack = range.querySelector(".price-slider__selected");
  const status = document.querySelector("#price-range-status");
  if (
    !minimumNumber ||
    !maximumNumber ||
    !minimumSlider ||
    !maximumSlider ||
    !selectedTrack ||
    !status
  ) {
    return;
  }

  const clamp = (value) => Math.min(maximum, Math.max(0, value));
  const formatPrice = (value) =>
    value.toLocaleString("fr-FR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });

  const readNumber = (input) =>
    input.value.trim() === "" ? Number.NaN : Number(input.value);

  function updateTrack(minimum, maximumValue) {
    const start = (minimum / maximum) * 100;
    const end = (maximumValue / maximum) * 100;
    range.style.setProperty("--range-start", `${start}%`);
    range.style.setProperty("--range-end", `${end}%`);
    status.textContent = `Sélection : ${formatPrice(minimum)} € à ${formatPrice(maximumValue)} € / jour`;
    minimumSlider.setAttribute("aria-valuetext", `Minimum ${formatPrice(minimum)} euros par jour`);
    maximumSlider.setAttribute("aria-valuetext", `Maximum ${formatPrice(maximumValue)} euros par jour`);
  }

  function syncFromNumbers(changed, commit = false) {
    let minimum = readNumber(minimumNumber);
    let maximumValue = readNumber(maximumNumber);
    if (!Number.isFinite(minimum) || !Number.isFinite(maximumValue)) {
      if (commit) {
        minimumNumber.value = minimumSlider.value;
        maximumNumber.value = maximumSlider.value;
      }
      return;
    }

    minimum = clamp(minimum);
    maximumValue = clamp(maximumValue);
    if (minimum > maximumValue) {
      if (changed === "minimum") {
        maximumValue = minimum;
        maximumNumber.value = maximumValue.toFixed(2);
      } else {
        minimum = maximumValue;
        minimumNumber.value = minimum.toFixed(2);
      }
    }

    minimumSlider.value = String(minimum);
    maximumSlider.value = String(maximumValue);
    if (commit) {
      minimumNumber.value = minimum.toFixed(2);
      maximumNumber.value = maximumValue.toFixed(2);
    }
    updateTrack(minimum, maximumValue);
  }

  function syncFromSliders(changed) {
    let minimum = Number(minimumSlider.value);
    let maximumValue = Number(maximumSlider.value);
    if (minimum > maximumValue) {
      if (changed === "minimum") maximumValue = minimum;
      else minimum = maximumValue;
    }

    minimumSlider.value = String(minimum);
    maximumSlider.value = String(maximumValue);
    minimumNumber.value = minimum.toFixed(2);
    maximumNumber.value = maximumValue.toFixed(2);
    updateTrack(minimum, maximumValue);
  }

  function prioritizeSlider(slider) {
    minimumSlider.style.zIndex = slider === minimumSlider ? "4" : "2";
    maximumSlider.style.zIndex = slider === maximumSlider ? "4" : "3";
  }

  minimumNumber.addEventListener("input", () => syncFromNumbers("minimum"));
  minimumNumber.addEventListener("change", () => syncFromNumbers("minimum", true));
  maximumNumber.addEventListener("input", () => syncFromNumbers("maximum"));
  maximumNumber.addEventListener("change", () => syncFromNumbers("maximum", true));
  minimumSlider.addEventListener("input", () => syncFromSliders("minimum"));
  maximumSlider.addEventListener("input", () => syncFromSliders("maximum"));

  for (const slider of [minimumSlider, maximumSlider]) {
    slider.addEventListener("pointerdown", () => prioritizeSlider(slider));
    slider.addEventListener("focus", () => prioritizeSlider(slider));
  }

  syncFromNumbers("minimum", true);
})();
