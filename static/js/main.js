
document.addEventListener("DOMContentLoaded", () => {
  // Scroll reveal
  const revealElements = document.querySelectorAll(".reveal");

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible", "active", "is-visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.08 });

  revealElements.forEach((element, index) => {
    element.style.transitionDelay = `${(index % 4) * 100}ms`;
    observer.observe(element);
  });

  // Mobile navigation
  const menuToggle = document.getElementById("menuToggle");
  const navLinks = document.getElementById("navLinks");

  if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
    });

    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Scroll progress
  const progress = document.getElementById("progress");

  function updateProgress() {
    if (!progress) return;
    const maxScroll =
      document.documentElement.scrollHeight - window.innerHeight;

    progress.style.width =
      `${maxScroll > 0 ? (window.scrollY / maxScroll) * 100 : 0}%`;
  }

  window.addEventListener("scroll", updateProgress, { passive: true });
  updateProgress();

  // Animated floating particles
  const canvas = document.createElement("canvas");
  canvas.id = "particle-background";

  Object.assign(canvas.style, {
    position: "fixed",
    inset: "0",
    width: "100%",
    height: "100%",
    pointerEvents: "none",
    zIndex: "0",
    opacity: "0.45"
  });

  document.body.prepend(canvas);

  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let particles = [];

  function resizeCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;

    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const count = Math.min(55, Math.floor(width / 18));

    particles = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      radius: Math.random() * 2 + 0.5,
      speed: Math.random() * 0.35 + 0.1,
      drift: (Math.random() - 0.5) * 0.3
    }));
  }

  function animateParticles() {
    ctx.clearRect(0, 0, width, height);

    particles.forEach((p) => {
      p.y -= p.speed;
      p.x += p.drift;

      if (p.y < -5) p.y = height + 5;
      if (p.x < -5) p.x = width + 5;
      if (p.x > width + 5) p.x = -5;

      ctx.beginPath();
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fillStyle = "#22d3ee";
      ctx.fill();
    });

    requestAnimationFrame(animateParticles);
  }

  resizeCanvas();
  window.addEventListener("resize", resizeCanvas);
  animateParticles();
});
