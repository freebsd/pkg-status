/*
 * Light/dark/system color theme.
 *
 * Loaded in <head> so the saved choice is applied to <html data-bs-theme>
 * before first paint. Wires every [data-theme-value] element as a chooser
 * and shows the current choice's icon in #theme-icon.
 * Depends on: Bootstrap 5.3 color modes, Bootstrap Icons, localStorage.
 */
(function () {
    'use strict';
    var KEY = 'pkgstatus-theme';
    var DEFAULT = 'light';
    var ICONS = {
        light: 'bi-sun-fill',
        dark: 'bi-moon-stars-fill',
        auto: 'bi-circle-half'
    };
    var media = window.matchMedia('(prefers-color-scheme: dark)');

    function stored() {
        var value = null;
        try {
            value = localStorage.getItem(KEY);
        } catch (e) {
            return DEFAULT;
        }
        return Object.prototype.hasOwnProperty.call(ICONS, value) ?
            value : DEFAULT;
    }

    function apply(choice) {
        var theme = choice;
        var icon = document.getElementById('theme-icon');

        if (choice === 'auto')
            theme = media.matches ? 'dark' : 'light';
        document.documentElement.setAttribute('data-bs-theme', theme);
        if (icon)
            icon.className = 'bi ' + ICONS[choice];
        document.querySelectorAll('[data-theme-value]').forEach(function (el) {
            var active = el.getAttribute('data-theme-value') === choice;
            el.classList.toggle('active', active);
            el.setAttribute('aria-pressed', active);
        });
    }

    apply(stored());

    media.addEventListener('change', function () {
        if (stored() === 'auto')
            apply('auto');
    });

    window.addEventListener('storage', function (e) {
        if (e.key === KEY)
            apply(stored());
    });

    document.addEventListener('DOMContentLoaded', function () {
        apply(stored());
        document.querySelectorAll('[data-theme-value]').forEach(function (el) {
            el.addEventListener('click', function () {
                var choice = el.getAttribute('data-theme-value');
                try {
                    localStorage.setItem(KEY, choice);
                } catch (e) {
                    /* Not saved; still switch this page. */
                }
                apply(choice);
            });
        });
    });
})();
