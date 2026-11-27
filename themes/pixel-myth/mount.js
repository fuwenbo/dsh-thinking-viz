STYLES['pixel-myth'] = { labelKey: 'style.pixel-myth', hintKey: 'style.pixel-myth.hint' };
STYLE_KEYS.push('pixel-myth');
SKINS['pixel-myth'] = function PixelMythSkin(props) {
  return h(PixelSkin, Object.assign({}, props, { themeId: 'pixel-myth' }));
};
