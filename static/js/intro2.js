function goPage(url){
const intro=document.getElementById("intro");
intro.classList.add("intro-up");

setTimeout(function(){
window.location.href=url;
},900);
}

function toggleMenu(){
let menu=document.getElementById("dropdown");
menu.style.display = (menu.style.display === "block") ? "none" : "block";
}
