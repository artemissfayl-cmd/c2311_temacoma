// ERA ЖАЛЮЗІ: доповнення лише для телефонів. script.js не змінюється.
(() => {
    const phone = matchMedia(document.getElementById('mobileStyles').media);
    const nav = document.querySelector('.navigation');
    const toggle = document.querySelector('.menu-toggle');

    // закриваємо меню через наявний обробник кнопки
    const closeMenu = () => { if (nav.classList.contains('active')) toggle.click(); };

    document.addEventListener('click', e => {
        if (phone.matches && !e.target.closest('.header')) closeMenu();
    });
    document.addEventListener('keydown', e => {
        if (phone.matches && e.key === 'Escape') closeMenu();
    });
    window.addEventListener('popstate', () => { if (phone.matches) closeMenu(); });

    // категорії стоять під товарами: після вибору повертаємось до товарів
    document.getElementById('categoryFilters').addEventListener('click', e => {
        if (phone.matches && e.target.closest('.filter-button')) {
            document.querySelector('.catalog-top').scrollIntoView({ behavior: 'smooth' });
        }
    });
})();
