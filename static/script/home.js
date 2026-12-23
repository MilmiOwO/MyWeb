const textElement = document.getElementById("greeting-message");
const words = ["안녕하세요.", "Hello."];

let wordIndex = 0;
let charIndex = 0;
let isDeleting = false;

function type() {
    if (!textElement) return;

    const currentWord = words[wordIndex];

    if (isDeleting) {
        textElement.textContent = currentWord.substring(0, charIndex - 1);
        charIndex--;
    } else {
        textElement.textContent = currentWord.substring(0, charIndex + 1);
        charIndex++;
    }

    let typeSpeed = isDeleting ? 50 : 150;

    if (!isDeleting && charIndex === currentWord.length) {
        typeSpeed = 10000;
        isDeleting = true;
    }
    else if (isDeleting && charIndex === 0) {
        isDeleting = false;
        wordIndex = (wordIndex + 1) % words.length;
        typeSpeed = 500;
    }

    setTimeout(type, typeSpeed);
}

window.addEventListener('load', () => {
    const scrollHint = document.getElementById('scroll-hint');
    if (!scrollHint || window.scrollY !== 0) return;

    const showTimeout = setTimeout(() => {
        scrollHint.classList.add('visible');
    }, 1000);

    window.addEventListener('scroll', () => {
        clearTimeout(showTimeout);
        scrollHint.classList.remove('visible');
    }, { once: true, passive: true });
});

document.addEventListener('DOMContentLoaded', () => {
    if (textElement) {
        setTimeout(type, 250);
    }

    const heading = document.querySelector('.aboutme-subheading');
    if (!heading || !('IntersectionObserver' in window)) return;

    heading.classList.add('pending');
    const observer = new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) return;

        heading.classList.replace('pending', 'visible');
        observer.disconnect();
    });
    observer.observe(heading);
});
