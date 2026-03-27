
let slideIndex = 0;

const slides = document.getElementById("slides");
const totalSlides = document.querySelectorAll(".slide").length;

const dotsContainer = document.getElementById("dots");

for(let i=0;i<totalSlides;i++){

let dot=document.createElement("span");
dot.classList.add("dot");
dot.onclick=()=>goToSlide(i);

dotsContainer.appendChild(dot);

}

updateDots();

function showSlide(){

slides.style.transform = `translateX(-${slideIndex*100}%)`;
updateDots();

}

function nextSlide(){

slideIndex++;

if(slideIndex>=totalSlides){
slideIndex=0;
}

showSlide();

resetTimer();

}

function prevSlide(){

slideIndex--;

if(slideIndex<0){
slideIndex=totalSlides-1;
}

showSlide();

resetTimer();

}

function goToSlide(n){

slideIndex=n;
showSlide();
resetTimer();

}

function updateDots(){

const dots=document.querySelectorAll(".dot");

dots.forEach(d=>d.classList.remove("active"));

dots[slideIndex].classList.add("active");

}

let autoSlide=setInterval(nextSlide,5000);

function resetTimer(){

clearInterval(autoSlide);
autoSlide=setInterval(nextSlide,5000);

}
