(() => {
    const WHATSAPP_NUMBER = '5511939432371';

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

    // 2. FAQ Accordion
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

    // 3. Service Card Quick-Select -> Pre-fills Quote Form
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
            }, 350);
        });
    });

    // 4. WhatsApp Quote Form Builder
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

    // 5. Footer Year
    const footerYear = document.getElementById('footer-year');
    if (footerYear) {
        footerYear.textContent = String(new Date().getFullYear());
    }
})();
