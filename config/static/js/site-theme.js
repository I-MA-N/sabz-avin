/* Apply the primary and secondary brand colors stored in SiteSetting. */
(function () {
  var root = document.documentElement;
  var primaryColor = root.dataset.primaryColor;
  var secondaryColor = root.dataset.secondaryColor;
  var hexColor = /^#[0-9a-fA-F]{6}$/;

  if (!primaryColor || !hexColor.test(primaryColor)) {
    return;
  }

  var options = { customColors: [] };
  if (secondaryColor && hexColor.test(secondaryColor)) {
    options.customColors.push({ name: 'secondary', value: secondaryColor });
  }

  mdui.setColorScheme(primaryColor, options);
})();
