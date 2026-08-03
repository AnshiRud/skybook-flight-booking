document.addEventListener('DOMContentLoaded', function () {
  var input        = document.getElementById('num_passengers');
  var carbonSpan   = document.getElementById('carbon-display');
  var priceSpan    = document.getElementById('price-display');

  // Exit cleanly if any element is missing (e.g. on non-booking pages)
  if (!input || !carbonSpan || !priceSpan) return;

  // Per-passenger rates are embedded as data attributes by Jinja2
  var carbonPerPax = parseFloat(carbonSpan.dataset.carbonPerPax);   // may be NaN if NULL
  var pricePerSeat = parseFloat(carbonSpan.dataset.pricePerSeat);   // always a number

  function updateTotals() {
    var passengers = parseInt(input.value, 10);

    // Guard: ignore non-positive or non-integer input
    if (isNaN(passengers) || passengers < 1) {
      carbonSpan.textContent = '—';
      priceSpan.textContent  = '—';
      return;
    }

    // Price total — always available
    priceSpan.textContent = '$' + (pricePerSeat * passengers).toFixed(2);

    // Carbon total — only if the flight has a carbon estimate
    if (!isNaN(carbonPerPax) && carbonPerPax > 0) {
      carbonSpan.textContent = (carbonPerPax * passengers).toFixed(2) + ' kg CO\u2082';
    } else {
      carbonSpan.textContent = 'N/A';
    }
  }

  // Update on every keystroke / spinner click
  input.addEventListener('input', updateTotals);

  // Run immediately so the display is correct on page load
  updateTotals();
});
