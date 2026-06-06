(function () {
  function installOfflineStyles() {
    if (document.getElementById('urzano-offline-hero-fix')) return;
    var style = document.createElement('style');
    style.id = 'urzano-offline-hero-fix';
    style.textContent = [
      '.widget.sliderWidget .widget-preserving-ratio-outer{position:relative!important;width:100%!important;}',
      '.grid-row-fullwidth{width:100%!important;max-width:none!important;margin-left:0!important;margin-right:0!important;}',
      '.grid-row-fullwidth>.grid-content,.grid-row-fullwidth .grid-column,.grid-row-fullwidth .widget-row,.grid-row-fullwidth .widget.sliderWidget{width:100%!important;max-width:none!important;margin-left:0!important;margin-right:0!important;}',
      '.widget.sliderWidget .widget-preserving-ratio-inner{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;}',
      '.widget.sliderWidget .tmdp-slider.full-size,.widget.sliderWidget .tmdp-slider{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;min-height:320px!important;overflow:hidden!important;}',
      '.widget.sliderWidget .tmdp-slide[data-bg]{position:absolute!important;inset:0!important;width:100%!important;max-width:none!important;height:100%!important;min-height:100%!important;margin:0!important;transform:none!important;background-size:cover!important;background-position:center center!important;background-repeat:no-repeat!important;visibility:hidden!important;opacity:0!important;display:block!important;}',
      '.widget.sliderWidget .tmdp-slide[data-bg].offline-active-slide{visibility:visible!important;opacity:1!important;z-index:1!important;}',
      '.widget.sliderWidget .tmdp-slide[data-bg].offline-active-slide .tmdp-layers,.widget.sliderWidget .tmdp-slide[data-bg].offline-active-slide .tmdp-layer{visibility:visible!important;opacity:1!important;}',
      '.widget.sliderWidget .tmdp-layers{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;}',
      '.widget.sliderWidget .tmdp-layer{position:absolute!important;display:block!important;}',
      '.widget.sliderWidget .tmdp-layer-image img{display:block!important;width:100%!important;height:auto!important;}',
      '.storeWidget .product-item,.product-list-wrapper .product-item,.catalogue-style-1 .product-item{visibility:visible!important;opacity:1!important;}',
      '.product-item img,.product-item .product-image,.product-item .image,.product-item [data-slide]{visibility:visible!important;opacity:1!important;background-size:contain!important;background-position:center center!important;background-repeat:no-repeat!important;}'
    ].join('\n');
    document.head.appendChild(style);
  }

  function assetUrl(path) {
    var scripts = document.getElementsByTagName('script');
    var src = '';
    for (var i = scripts.length - 1; i >= 0; i--) {
      if ((scripts[i].getAttribute('src') || '').indexOf('offline.js') !== -1) {
        src = scripts[i].src;
        break;
      }
    }
    return src ? new URL(path, src).href : path;
  }

  function applyOfflineVisibility(root) {
    root = root || document;
    root.querySelectorAll('.lazyAnimation, [data-animation], .tmdp-layer, .tmdp-slide').forEach(function (el) {
      el.style.visibility = 'visible';
      if (getComputedStyle(el).opacity === '0') el.style.opacity = '1';
    });
    root.querySelectorAll('.tmdp-slider').forEach(function (slider) {
      slider.style.position = 'relative';
      slider.style.width = '100%';
      slider.style.height = '100%';
      if (!slider.style.minHeight) slider.style.minHeight = '320px';
    });
    root.querySelectorAll('.tmdp-slider').forEach(function (slider) {
      var slides = slider.querySelectorAll('.tmdp-slide[data-bg]');
      var current = slider.hasAttribute('data-offline-active-index')
        ? parseInt(slider.getAttribute('data-offline-active-index') || '0', 10)
        : 0;
      slides.forEach(function (slide, index) {
        var on = index === current;
        slide.style.display = 'block';
        slide.style.visibility = on ? 'visible' : 'hidden';
        slide.style.opacity = on ? '1' : '0';
        slide.style.position = 'absolute';
        slide.style.left = '0';
        slide.style.top = '0';
        slide.style.right = '0';
        slide.style.bottom = '0';
        slide.style.width = '100%';
        slide.style.height = '100%';
        slide.classList.toggle('offline-active-slide', on);
      });
    });
    root.querySelectorAll('.tmdp-slide[data-bg]').forEach(function (slide) {
      slide.style.display = 'block';
    });
  }

  function showSlide(slider, index) {
    var slides = slider.querySelectorAll('.tmdp-slide[data-bg]');
    if (!slides.length) return;
    var active = ((index % slides.length) + slides.length) % slides.length;
    slides.forEach(function (slide, i) {
      var on = i === active;
      slide.style.display = 'block';
      slide.style.visibility = on ? 'visible' : 'hidden';
      slide.style.opacity = on ? '1' : '0';
      slide.style.zIndex = on ? '1' : '0';
      slide.classList.toggle('offline-active-slide', on);
    });
    slider.setAttribute('data-offline-active-index', String(active));
  }

  function startOfflineSliders(root) {
    root = root || document;
    root.querySelectorAll('.tmdp-slider').forEach(function (slider) {
      var slides = slider.querySelectorAll('.tmdp-slide[data-bg]');
      if (slides.length < 2 || slider.getAttribute('data-offline-slider-started') === 'true') return;
      slider.setAttribute('data-offline-slider-started', 'true');
      showSlide(slider, 0);
      window.setInterval(function () {
        var current = parseInt(slider.getAttribute('data-offline-active-index') || '0', 10);
        showSlide(slider, current + 1);
      }, 4500);
    });
  }

  function applyOfflineImages(root) {
    root = root || document;
    root.querySelectorAll('[data-bg], [data-parallax]').forEach(function (el) {
      var src = el.getAttribute('data-bg') || el.getAttribute('data-parallax');
      if (!src) return;
      el.style.backgroundImage = 'url("' + src + '")';
      if (!el.style.backgroundSize) el.style.backgroundSize = 'cover';
      if (!el.style.backgroundPosition) el.style.backgroundPosition = 'center center';
      if (!el.style.backgroundRepeat) el.style.backgroundRepeat = 'no-repeat';
    });
    root.querySelectorAll('[data-slide]').forEach(function (el) {
      var src = el.getAttribute('data-slide');
      if (!src) return;
      el.style.backgroundImage = 'url("' + src + '")';
      if (!el.style.backgroundSize) el.style.backgroundSize = 'cover';
      if (!el.style.backgroundPosition) el.style.backgroundPosition = 'center center';
      if (!el.style.backgroundRepeat) el.style.backgroundRepeat = 'no-repeat';
    });
    root.querySelectorAll('.tmdp-slide[data-bg]').forEach(function (el) {
      if (!el.style.minHeight) el.style.minHeight = '100%';
    });
    root.querySelectorAll('.widget-preserving-ratio-inner[data-slide]').forEach(function (el) {
      var src = el.getAttribute('data-slide');
      if (!src) return;
      el.style.backgroundImage = 'url("' + src + '")';
      el.style.backgroundSize = 'contain';
      el.style.backgroundPosition = 'center center';
      el.style.backgroundRepeat = 'no-repeat';
    });
  }

  function applySiteCredit() {
    document.querySelectorAll('#sitecredit').forEach(function (el) {
      if (el.querySelector('.siteCreditFGVSection')) return;
      var fabulous = assetUrl('../images/fabulousmedia.svg');
      var commercially = assetUrl('../images/gocommercially.svg');
      el.innerHTML =
        '<div class="siteCreditFGVSection">' +
        '<style>.siteCreditFGVSection{float:right;height:25px;background-color:#f7f9f9;border:0;box-shadow:0 0 10px .5px #424949;border-radius:17px;padding:1px 3px 0 5px!important}.siteCreditFGVSection .icons{padding:2px;width:18px!important;text-align:center;margin:1px}.siteCreditFGVSection .icons:hover{animation:siteCreditShake .5s ease-in-out}@keyframes siteCreditShake{0%,100%{transform:translateX(0)}20%,60%{transform:translateX(-1.5px)}40%,80%{transform:translateX(1.5px)}}@media (min-width:360px) and (max-width:768px){.siteCreditFGVSection{width:53px;height:25px;margin:auto;margin-top:5px;float:none}}</style>' +
        '<a title="Digital Marketing Agency" href="#" aria-label="Digital Marketing Agency"><img alt="Digital Marketing Agency" class="icons" src="' + fabulous + '"></a>' +
        '<a title="Digital Marketing Platform" href="#" aria-label="Digital Marketing Platform"><img alt="Digital Marketing Platform" class="icons" src="' + commercially + '"></a>' +
        '</div>';
    });
  }

  function notice(form) {
    var old = form.querySelector('.offline-form-notice');
    if (old) return old;
    var el = document.createElement('p');
    el.className = 'offline-form-notice';
    el.style.cssText = 'margin-top:10px;color:#466b28;font-size:14px;';
    el.textContent = 'This static offline copy keeps the form visible, but online submission is disabled.';
    form.appendChild(el);
    return el;
  }
  document.addEventListener('submit', function (event) {
    var form = event.target;
    if (form && form.matches('form')) {
      event.preventDefault();
      notice(form);
    }
  }, true);
  document.addEventListener('click', function (event) {
    var a = event.target.closest && event.target.closest('a[href="#"]');
    if (a) event.preventDefault();
  });
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      installOfflineStyles();
      applyOfflineImages(document);
      applyOfflineVisibility(document);
      startOfflineSliders(document);
      applySiteCredit();
    });
  } else {
    installOfflineStyles();
    applyOfflineImages(document);
    applyOfflineVisibility(document);
    startOfflineSliders(document);
    applySiteCredit();
  }
  window.addEventListener('load', function () {
    installOfflineStyles();
    applyOfflineImages(document);
    applyOfflineVisibility(document);
    startOfflineSliders(document);
    applySiteCredit();
  });
  if ('MutationObserver' in window) {
    new MutationObserver(function () {
      installOfflineStyles();
      applyOfflineImages(document);
      applyOfflineVisibility(document);
      startOfflineSliders(document);
      applySiteCredit();
    })
      .observe(document.documentElement, { childList: true, subtree: true });
  }
}());
