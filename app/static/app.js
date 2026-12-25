// Front-end logic: fill unit lists, swap units, call /convert and show the result.
(function () {
  const unitCategory = window.UNIT_CATEGORY; // e.g. { km: "distance", mi: "distance", ... }
  const unitNames = window.UNIT_NAMES;       // e.g. { km: "kilometers", ... }

  const form = document.getElementById("converter-form");
  const valueInput = document.getElementById("value");
  const categorySelect = document.getElementById("category");
  const fromSelect = document.getElementById("from-unit");
  const toSelect = document.getElementById("to-unit");
  const swapButton = document.getElementById("swap-button");
  const convertButton = document.getElementById("convert-button");
  const resultBox = document.getElementById("result");

  function unitsForCategory(category) {
    return Object.keys(unitCategory).filter(function (unit) {
      return unitCategory[unit] === category;
    });
  }

  function fillUnitLists() {
    const units = unitsForCategory(categorySelect.value);
    fromSelect.innerHTML = "";
    toSelect.innerHTML = "";
    units.forEach(function (unit) {
      const label = unit.toUpperCase() + " (" + unitNames[unit] + ")";
      fromSelect.add(new Option(label, unit));
      toSelect.add(new Option(label, unit));
    });
    fromSelect.selectedIndex = 0;
    toSelect.selectedIndex = 1;
    clearResult();
  }

  function clearResult() {
    resultBox.className = "result";
    resultBox.textContent = "";
  }

  function showError(message) {
    resultBox.className = "result error";
    resultBox.textContent = message;
  }

  function showSuccess(data) {
    resultBox.className = "result success";
    resultBox.textContent =
      data.value + " " + unitNames[data.from] + " = " + data.result + " " + data.unit;
  }

  swapButton.addEventListener("click", function () {
    const oldFrom = fromSelect.value;
    fromSelect.value = toSelect.value;
    toSelect.value = oldFrom;
    clearResult();
  });

  categorySelect.addEventListener("change", fillUnitLists);

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    const value = valueInput.value.trim();
    if (value === "") {
      showError("Please enter a value to convert.");
      valueInput.focus();
      return;
    }

    // The server validates the number and the units and returns 400 with a message.
    const query = new URLSearchParams({ value: value, from: fromSelect.value, to: toSelect.value });
    convertButton.disabled = true;
    try {
      const response = await fetch("/convert?" + query.toString());
      const data = await response.json();
      if (response.ok) {
        showSuccess(data);
      } else {
        showError(data.error || "Conversion failed.");
      }
    } catch (error) {
      showError("Could not reach the server. Please try again.");
    } finally {
      convertButton.disabled = false;
    }
  });

  fillUnitLists();
})();
