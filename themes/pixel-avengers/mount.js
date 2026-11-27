    STYLES['pixel-avengers'] = {
      labelKey: 'style.pixel-avengers',
      hintKey: 'style.pixel-avengers.hint'
    };
    STYLE_KEYS.push('pixel-avengers');
    SKINS['pixel-avengers'] = function PixelAvengersSkin(props) {
      return h(PixelSkin, Object.assign({}, props, { themeId: 'pixel-avengers' }));
    };
