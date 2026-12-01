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
