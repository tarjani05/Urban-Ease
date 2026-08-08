document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.getElementById("navToggle");
  var mobileNav = document.getElementById("mobileNav");
  if (toggle && mobileNav) {
    toggle.addEventListener("click", function () {
      mobileNav.classList.toggle("is-open");
    });
  }

  // Auto-dismiss flash messages after a few seconds
  document.querySelectorAll(".flash").forEach(function (el) {
    setTimeout(function () {
      el.style.transition = "opacity .4s ease";
      el.style.opacity = "0";
    }, 4500);
  });

  // Confirm before cancelling a booking
  document.querySelectorAll(".js-confirm-cancel").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!confirm("Cancel this booking? This can't be undone.")) {
        e.preventDefault();
      }
    });
  });
});
