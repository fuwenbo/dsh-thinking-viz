/* Mount pixel-elden into the style dock.
   Integration places this file right before the dock anchor. */

STYLES['pixel-elden'] = {
  labelKey: 'style.pixel-elden',
  hintKey: 'style.pixel-elden.hint'
};
STYLE_KEYS.push('pixel-elden');
SKINS['pixel-elden'] = function PixelEldenSkin(props) {
  return h(PixelSkin, Object.assign({}, props, { themeId: 'pixel-elden' }));
};
