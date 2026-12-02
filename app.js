document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".option").forEach(option => {
    option.addEventListener("click", () => {
      document.querySelectorAll(".option").forEach(o => o.classList.remove("selected"));
      option.classList.add("selected");
    });
  });
  document.querySelectorAll(".flash").forEach(f => {
    setTimeout(() => { f.style.opacity = "0"; f.style.transform = "translateY(-5px)"; }, 4500);
  });
});
