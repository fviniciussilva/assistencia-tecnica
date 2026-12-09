(() => {
    const WHATSAPP_NUMBER = '5511939432371';
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // 1. Mobile Menu
    const btnMobile = document.getElementById('mobile-menu-button');
    const menuMobile = document.getElementById('mobile-menu');

    const closeMobileMenu = () => {
        if (!btnMobile || !menuMobile) return;
        menuMobile.classList.add('hidden');
        btnMobile.setAttribute('aria-expanded', 'false');
        btnMobile.setAttribute('aria-label', 'Abrir menu');
    };

    if (btnMobile && menuMobile) {
        btnMobile.addEventListener('click', () => {
            const isOpening = menuMobile.classList.contains('hidden');
            menuMobile.classList.toggle('hidden');
            btnMobile.setAttribute('aria-expanded', String(isOpening));
            btnMobile.setAttribute('aria-label', isOpening ? 'Fechar menu' : 'Abrir menu');
        });

        menuMobile.querySelectorAll('a').forEach((link) => {
            link.addEventListener('click', closeMobileMenu);
        });

        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape') closeMobileMenu();
        });
    }

    // 2. Scroll Progress Bar & Dynamic Header Glass State (rAF throttled)
    const progressBar = document.getElementById('scroll-progress');
    const siteHeader = document.getElementById('site-header');
    let scrollTicking = false;

    const updateScrollUI = () => {
        const scrollTop = window.scrollY || document.documentElement.scrollTop;

        if (siteHeader) {
            siteHeader.classList.toggle('is-scrolled', scrollTop > 24);
        }

        if (progressBar) {
            const docHeight = document.documentElement.scrollHeight - window.innerHeight;
            const progress = docHeight > 0 ? Math.min(Math.max(scrollTop / docHeight, 0), 1) : 0;
            progressBar.style.transform = `scaleX(${progress.toFixed(4)})`;
        }

        scrollTicking = false;
    };

    window.addEventListener(
        'scroll',
        () => {
            if (!scrollTicking) {
                window.requestAnimationFrame(updateScrollUI);
                scrollTicking = true;
            }
        },
        { passive: true }
    );
    updateScrollUI();

    // 3. Navigation ScrollSpy (Highlights active section in top navbar)
    const navLinks = Array.from(document.querySelectorAll('.nav-link[href^="#"]'));
    if (navLinks.length > 0 && 'IntersectionObserver' in window) {
        const linkMap = new Map();
        navLinks.forEach((link) => {
            const id = link.getAttribute('href')?.slice(1);
            if (id) linkMap.set(id, link);
        });

        const spyObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        const activeId = entry.target.id;
                        navLinks.forEach((lnk) => lnk.classList.remove('is-active'));
                        const activeLink = linkMap.get(activeId);
                        if (activeLink) activeLink.classList.add('is-active');
                    }
                });
            },
            { rootMargin: '-35% 0px -55% 0px', threshold: 0 }
        );

        linkMap.forEach((_, id) => {
            const section = document.getElementById(id);
            if (section) spyObserver.observe(section);
        });
    }

    // 4. Staggered Scroll Reveal Animations
    document.querySelectorAll('[data-stagger]').forEach((group) => {
        const step = Number(group.getAttribute('data-stagger')) || 80;
        Array.from(group.children).forEach((child, index) => {
            if (child.hasAttribute('data-reveal') && !child.style.getPropertyValue('--reveal-delay')) {
                child.style.setProperty('--reveal-delay', `${Math.min(index * step, 420)}ms`);
            }
        });
    });

    const revealElements = document.querySelectorAll('[data-reveal]');
    if (revealElements.length > 0) {
        if (prefersReducedMotion || !('IntersectionObserver' in window)) {
            revealElements.forEach((el) => el.classList.add('is-visible'));
        } else {
            const revealObserver = new IntersectionObserver(
                (entries, observer) => {
                    entries.forEach((entry) => {
                        if (entry.isIntersecting) {
                            entry.target.classList.add('is-visible');
                            observer.unobserve(entry.target);
                        }
                    });
                },
                { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
            );

            revealElements.forEach((el) => revealObserver.observe(el));
        }
    }

    // 5. Interactive Gold Cursor Spotlight on Luxury Cards (Fine pointer devices only)
    if (!prefersReducedMotion && window.matchMedia('(pointer: fine)').matches) {
        document.querySelectorAll('.card-luxury').forEach((card) => {
            card.addEventListener(
                'pointermove',
                (event) => {
                    const rect = card.getBoundingClientRect();
                    card.style.setProperty('--mouse-x', `${(event.clientX - rect.left).toFixed(1)}px`);
                    card.style.setProperty('--mouse-y', `${(event.clientY - rect.top).toFixed(1)}px`);
                },
                { passive: true }
            );
        });
    }

    // 6. Floating WhatsApp Smart Welcome Badge
    const floatWaBtn = document.getElementById('float-wa-btn');
    if (floatWaBtn && !prefersReducedMotion) {
        window.setTimeout(() => {
            floatWaBtn.classList.add('show-hint');
            window.setTimeout(() => {
                floatWaBtn.classList.remove('show-hint');
            }, 5500);
        }, 2800);
    }

    // 7. FAQ Accordion
    document.querySelectorAll('.faq-question').forEach((button) => {
        button.addEventListener('click', () => {
            const targetId = button.getAttribute('aria-controls');
            const answer = targetId ? document.getElementById(targetId) : null;
            if (!answer) return;

            const shouldOpen = answer.hidden;

            document.querySelectorAll('#perguntas .faq-question').forEach((item) => {
                item.setAttribute('aria-expanded', 'false');
                const id = item.getAttribute('aria-controls');
                const panel = id ? document.getElementById(id) : null;
                if (panel) panel.hidden = true;
                const icon = item.querySelector('svg');
                if (icon) icon.classList.remove('rotate-180');
            });

            if (shouldOpen) {
                answer.hidden = false;
                button.setAttribute('aria-expanded', 'true');
                const icon = button.querySelector('svg');
                if (icon) icon.classList.add('rotate-180');
            }
        });
    });

    // 8. Service Card Quick-Select -> Pre-fills Quote Form with Subtle Highlight
    const serviceSelect = document.getElementById('requested-service');
    const modelInput = document.getElementById('device-model');

    document.querySelectorAll('[data-service]').forEach((trigger) => {
        trigger.addEventListener('click', () => {
            const selectedService = trigger.getAttribute('data-service');
            if (serviceSelect && selectedService) {
                const optionExists = Array.from(serviceSelect.options).some(
                    (opt) => opt.value === selectedService
                );
                if (optionExists) {
                    serviceSelect.value = selectedService;
                }
            }
            window.setTimeout(() => {
                if (modelInput) modelInput.focus({ preventScroll: true });
            }, 380);
        });
    });

    // 9. WhatsApp Quote Form Builder
    const form = document.getElementById('request-form');
    if (form) {
        form.addEventListener('submit', (event) => {
            event.preventDefault();
            if (!form.reportValidity()) return;

            const submitButton = form.querySelector('[type="submit"]');
            if (submitButton) submitButton.disabled = true;

            const data = new FormData(form);
            const model = String(data.get('model') || '').trim();
            const service = String(data.get('service') || '').trim();
            const region = String(data.get('region') || '').trim();
            const details = String(data.get('details') || '').trim();

            const lines = [
                'Olá! Vim pelo site da Solucell SP e gostaria de um orçamento rápido.',
                `• Modelo do aparelho: ${model}`,
                `• Serviço: ${service}`
            ];

            if (region) {
                lines.push(`• Bairro/Região em SP: ${region}`);
            }

            lines.push(
                `• Problema relatado: ${details}`,
                '',
                '(Ciente: não enviarei senhas, PINs nem códigos de verificação.)'
            );

            const whatsappUrl = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(lines.join('\n'))}`;
            const popup = window.open(whatsappUrl, '_blank', 'noopener,noreferrer');

            if (!popup) {
                window.location.href = whatsappUrl;
                return;
            }

            if (submitButton) submitButton.disabled = false;
        });
    }

    // 10. Footer Year
    const footerYear = document.getElementById('footer-year');
    if (footerYear) {
        footerYear.textContent = String(new Date().getFullYear());
    }
})();
