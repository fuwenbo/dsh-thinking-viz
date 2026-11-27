STYLES['pixel-wizard'] = { labelKey: 'style.pixel-wizard', hintKey: 'style.pixel-wizard.hint' };
STYLE_KEYS.push('pixel-wizard');
SKINS['pixel-wizard'] = function PixelWizardSkin(props) {
  return h(PixelSkin, Object.assign({}, props, { themeId: 'pixel-wizard' }));
};
