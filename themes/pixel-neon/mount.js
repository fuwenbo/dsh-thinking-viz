/* PIXEL-04 mount — registers the Vice City Nights style and skin.
 *
 * Injected by the integration step after the engine block has been defined
 * (STYLES / STYLE_KEYS / SKINS live above the dock), so the settings panel
 * can list the style and the renderer can pick the skin by key.
 */
(function registerPixelNeon() {
  const slug = 'pixel-neon';
  STYLES[slug] = { labelKey: 'style.' + slug, hintKey: 'style.' + slug + '.hint' };
  if (STYLE_KEYS.indexOf(slug) < 0) STYLE_KEYS.push(slug);
  SKINS[slug] = function PixelNeonSkin(props) {
    return h(PixelSkin, Object.assign({}, props, { themeId: slug }));
  };
})();
