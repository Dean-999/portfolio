// Shared behaviour for every page.

// Fade content in as it scrolls into view
const revealObserver = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    entry.target.classList.add("is-in");
    revealObserver.unobserve(entry.target);
  }
}, { rootMargin: "0px 0px -8% 0px" });
document.querySelectorAll("[data-reveal]").forEach((el) => revealObserver.observe(el));

// Home page: show the top navigation once the hero has scrolled away
const hero = document.querySelector(".hero");
if (hero) {
  document.body.classList.add("has-hero");
  new IntersectionObserver(([entry]) => {
    document.body.classList.toggle("past-hero", entry.intersectionRatio < 0.1);
  }, { threshold: [0.1] }).observe(hero);
}

// On narrow screens the nav links scroll sideways; bring the current page's link into view
const current = document.querySelector(".topnav ul a[aria-current]");
if (current) {
  const ul = current.closest("ul");
  ul.scrollLeft = current.parentElement.offsetLeft - ul.offsetLeft - 8;
}

// Photo strips: click a photo to open it full-screen; arrows, swipe and Esc navigate
const viewer = document.createElement("dialog");
viewer.className = "viewer";
viewer.setAttribute("aria-label", "Photo viewer");
viewer.innerHTML = `
  <div class="viewer-stage"></div>
  <p class="viewer-bar"><span class="viewer-caption"></span><span class="viewer-count"></span></p>
  <button class="viewer-btn viewer-close" type="button" aria-label="Close">×</button>
  <button class="viewer-btn viewer-prev" type="button" aria-label="Previous photo">‹</button>
  <button class="viewer-btn viewer-next" type="button" aria-label="Next photo">›</button>`;
document.body.append(viewer);
const stage = viewer.querySelector(".viewer-stage");
let shots = [];
let index = 0;

function show(i) {
  index = (i + shots.length) % shots.length;
  const shot = shots[index];
  const thumb = shot.querySelector("img");
  let media;
  if (shot.dataset.video) {
    media = document.createElement("video");
    Object.assign(media, { src: shot.dataset.video, poster: thumb.src, controls: true, autoplay: true, playsInline: true });
  } else {
    media = new Image();
    media.src = shot.dataset.full;
    media.alt = thumb.alt;
  }
  stage.replaceChildren(media);
  viewer.querySelector(".viewer-caption").textContent = thumb.alt || shot.getAttribute("aria-label") || "";
  viewer.querySelector(".viewer-count").textContent = `${index + 1} / ${shots.length}`;
  const single = shots.length < 2;
  viewer.querySelector(".viewer-prev").hidden = single;
  viewer.querySelector(".viewer-next").hidden = single;
}

document.addEventListener("click", (event) => {
  const shot = event.target.closest(".shot");
  if (!shot) return;
  shots = [...shot.closest(".gallery").querySelectorAll(".shot")];
  show(shots.indexOf(shot));
  viewer.showModal();
});
viewer.querySelector(".viewer-close").addEventListener("click", () => viewer.close());
viewer.querySelector(".viewer-prev").addEventListener("click", () => show(index - 1));
viewer.querySelector(".viewer-next").addEventListener("click", () => show(index + 1));
viewer.addEventListener("click", (event) => { if (event.target === viewer || event.target === stage) viewer.close(); });
viewer.addEventListener("close", () => stage.replaceChildren());
viewer.addEventListener("keydown", (event) => {
  if (event.key === "ArrowLeft") show(index - 1);
  if (event.key === "ArrowRight") show(index + 1);
});
let touchX = null;
viewer.addEventListener("touchstart", (event) => { touchX = event.touches[0].clientX; }, { passive: true });
viewer.addEventListener("touchend", (event) => {
  const dx = event.changedTouches[0].clientX - touchX;
  if (Math.abs(dx) > 50 && shots.length > 1) show(index + (dx < 0 ? 1 : -1));
});
