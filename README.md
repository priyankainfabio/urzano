# Urzano Static Mirror

This is a fully self-contained static mirror of urzano.com generated for offline hosting.

## Deployment

- GitHub Pages: publish the `docs/` directory.
- Vercel: deploy this repository; `vercel.json` points output to `docs/`.
- No build step or server runtime is required.

## Local Structure

- HTML pages live in `docs/` with clean directory URLs.
- Local assets live under `docs/assets/`.
- Forms are visible, but submissions are intercepted with an offline notice.
- Analytics, trackers, Google Fonts, CDN preconnects, and third-party runtime calls were removed or localized.

## Mirrored Routes

- `/` -> `docs/index.html`
- `/about-us` -> `docs/about-us/index.html`
- `/contact-us` -> `docs/contact-us/index.html`
- `/services` -> `docs/services/index.html`
- `/store` -> `docs/store/index.html`
- `/blog` -> `docs/blog/index.html`
- `/joint-pain` -> `docs/joint-pain/index.html`
- `/erectile-dysfunction` -> `docs/erectile-dysfunction/index.html`
- `/thyroid` -> `docs/thyroid/index.html`
- `/cholesterol` -> `docs/cholesterol/index.html`
- `/depression` -> `docs/depression/index.html`
- `/diabetes` -> `docs/diabetes/index.html`
- `/immune-system` -> `docs/immune-system/index.html`
- `/hair-growth` -> `docs/hair-growth/index.html`
- `/refund-and-exchange-policy` -> `docs/refund-and-exchange-policy/index.html`
- `/store/cart` -> `docs/store/cart/index.html`
- `/store/urzano-vegan-omega-oil` -> `docs/store/urzano-vegan-omega-oil/index.html`
- `/store/urzano-osteo-ciss` -> `docs/store/urzano-osteo-ciss/index.html`
- `/store/urzano-glucosamine-super-x` -> `docs/store/urzano-glucosamine-super-x/index.html`
- `/store/urzano-x-pain` -> `docs/store/urzano-x-pain/index.html`
- `/store/urzano-garlic` -> `docs/store/urzano-garlic/index.html`
- `/store/page/1` -> `docs/store/page/1/index.html`
- `/store/page/3` -> `docs/store/page/3/index.html`
- `/store/page/4` -> `docs/store/page/4/index.html`
- `/store/category/immune-system/page/1` -> `docs/store/category/immune-system/page/1/index.html`
- `/store/urzano-liver-x-capsule` -> `docs/store/urzano-liver-x-capsule/index.html`
- `/store/green-coffee-bean` -> `docs/store/green-coffee-bean/index.html`
- `/store/urzano-garcinia-cambogia` -> `docs/store/urzano-garcinia-cambogia/index.html`
- `/store/urzano-shilajit` -> `docs/store/urzano-shilajit/index.html`
- `/store/urzano-curcumin-plus` -> `docs/store/urzano-curcumin-plus/index.html`
- `/store/urzano-gluta-c` -> `docs/store/urzano-gluta-c/index.html`
- `/store/urzano-pre-pro-digest` -> `docs/store/urzano-pre-pro-digest/index.html`
- `/store/urzano-aloe-vera` -> `docs/store/urzano-aloe-vera/index.html`
- `/store/urzano-protomax-90` -> `docs/store/urzano-protomax-90/index.html`
- `/store/urzano-papaya-leaf` -> `docs/store/urzano-papaya-leaf/index.html`
- `/store/urzano-safed-musli` -> `docs/store/urzano-safed-musli/index.html`
- `/store/urzano-milk-thistle` -> `docs/store/urzano-milk-thistle/index.html`
- `/store/urzano-bp-norm` -> `docs/store/urzano-bp-norm/index.html`
- `/store/urzano-bio-spirulina` -> `docs/store/urzano-bio-spirulina/index.html`
- `/store/urzano-immunx` -> `docs/store/urzano-immunx/index.html`
- `/store/urzano-betain-hcl` -> `docs/store/urzano-betain-hcl/index.html`
- `/store/category/immune-system/page/2` -> `docs/store/category/immune-system/page/2/index.html`
- `/store/urzano-ldlx` -> `docs/store/urzano-ldlx/index.html`
- `/store/urzano-tranquil-stress-buster` -> `docs/store/urzano-tranquil-stress-buster/index.html`
- `/store/urzano-primrose-omega` -> `docs/store/urzano-primrose-omega/index.html`
- `/store/urzano-ganoderma` -> `docs/store/urzano-ganoderma/index.html`
- `/store/category/hair-growth` -> `docs/store/category/hair-growth/index.html`
- `/store/category/immune-system` -> `docs/store/category/immune-system/index.html`
- `/store/category/pharma` -> `docs/store/category/pharma/index.html`
- `/store/checkout` -> `docs/store/checkout/index.html`
- `/store/urzano-daibcol` -> `docs/store/urzano-daibcol/index.html`
- `/store/category/cholesterol` -> `docs/store/category/cholesterol/index.html`
- `/store/category/depression` -> `docs/store/category/depression/index.html`
- `/store/category/diabetes` -> `docs/store/category/diabetes/index.html`
- `/store/category/healthy` -> `docs/store/category/healthy/index.html`
- `/store/category/thyroid` -> `docs/store/category/thyroid/index.html`
- `/store/category/weight-loss` -> `docs/store/category/weight-loss/index.html`
- `/store/page/2` -> `docs/store/page/2/index.html`
- `/store/page/5` -> `docs/store/page/5/index.html`
- `/store/urzano-boswellia-serrata` -> `docs/store/urzano-boswellia-serrata/index.html`
- `/store/urzano-brahmi` -> `docs/store/urzano-brahmi/index.html`
- `/store/urzano-calzim-ciss-bone-regenerator` -> `docs/store/urzano-calzim-ciss-bone-regenerator/index.html`
- `/store/urzano-grape-seed` -> `docs/store/urzano-grape-seed/index.html`
- `/store/urzano-green-tea` -> `docs/store/urzano-green-tea/index.html`
- `/store/urzano-gut-heal-vegan-protein` -> `docs/store/urzano-gut-heal-vegan-protein/index.html`
- `/store/urzano-magnesium-quattro` -> `docs/store/urzano-magnesium-quattro/index.html`
- `/store/urzano-moringa` -> `docs/store/urzano-moringa/index.html`
- `/store/urzano-noni` -> `docs/store/urzano-noni/index.html`
- `/store/urzano-slim-x5` -> `docs/store/urzano-slim-x5/index.html`
- `/store/urzano-tribulus-terrestris` -> `docs/store/urzano-tribulus-terrestris/index.html`
- `/store/urzano-turmeric-protomax` -> `docs/store/urzano-turmeric-protomax/index.html`
- `/store/urzano-thyro-x` -> `docs/store/urzano-thyro-x/index.html`
- `/store/sleepwell` -> `docs/store/sleepwell/index.html`
- `/store/urzano-ashwa-max` -> `docs/store/urzano-ashwa-max/index.html`
- `/store/urzano-garcinia-slimmer-fat-burner` -> `docs/store/urzano-garcinia-slimmer-fat-burner/index.html`
- `/store/urzano-ginseng` -> `docs/store/urzano-ginseng/index.html`
- `/store/urzano-gymnema-sugar-key` -> `docs/store/urzano-gymnema-sugar-key/index.html`
- `/store/urzano-kavach` -> `docs/store/urzano-kavach/index.html`
- `/store/urzano-nutrilizer-mag` -> `docs/store/urzano-nutrilizer-mag/index.html`
- `/store/urzano-protomax` -> `docs/store/urzano-protomax/index.html`

## Unavoidable External Dependencies

None for runtime CSS, JavaScript, images, fonts, video, documents, or JSON. Social/media links that would leave the offline mirror have been replaced with inert `#` links.

## Summary of Modifications

- Downloaded site HTML and static assets into `docs/assets/`.
- Rewrote asset URLs to local relative paths.
- Removed Google Fonts and replaced with local/system fallback CSS.
- Removed analytics, tracking, ads, pixels, preconnects, and remote runtime dependencies.
- Disabled form submissions gracefully for offline use.
- Added `.nojekyll` and `vercel.json` for static deployment.
