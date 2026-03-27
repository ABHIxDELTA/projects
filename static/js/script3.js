const slides = document.querySelectorAll(".head");
let index = 0;

function showSlide() {
  slides.forEach(slide => slide.classList.remove("active"));

  slides[index].classList.add("active");

  index++;

  if (index >= slides.length) {
    index = 0;
  }
}


setInterval(showSlide, 5000);

showSlide();