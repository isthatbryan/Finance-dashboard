const openBtn = document.getElementById("log-btn");
const modal = document.getElementById("modal");
const closeBtn = document.getElementById("close-btn");

openBtn.addEventListener("click", ()=>{
    modal.classList.add("open");
});

closeBtn.addEventListener("click", ()=>{
    modal.classList.remove("open");
});

const openListBtn = document.getElementById("list-btn");
const modalHistory = document.getElementById("modal-history");
const closeListBtn = document.getElementById("close-list-btn");

openListBtn.addEventListener("click", ()=>{
    modalHistory.classList.add("open");
});

closeListBtn.addEventListener("click", ()=>{
    modalHistory.classList.remove("open");
});

