STYLES['pixel-resident'] = {
  labelKey: 'style.pixel-resident',
  hintKey: 'style.pixel-resident.hint'
};
STYLE_KEYS.push('pixel-resident');
SKINS['pixel-resident'] = function PixelResidentSkin(props) {
  return h(PixelSkin, Object.assign({}, props, { themeId: 'pixel-resident' }));
};
