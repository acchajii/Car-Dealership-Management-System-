document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".nav-links");
  if (toggle && nav) toggle.addEventListener("click", () => nav.classList.toggle("open"));
  document.querySelectorAll(".flash").forEach((item) => {
    setTimeout(() => { item.style.opacity = "0"; item.style.transform = "translateY(-6px)"; }, 4500);
    setTimeout(() => item.remove(), 5000);
  });
});
