import 'package:flutter/material.dart';

import 'app_spacing.dart';

abstract final class AppSurfaces {
  static const double _borderAlpha = 0.7;
  static const double _shadowAlpha = 0.07;
  static const double _blur = 18;
  static const double _shadowOffset = 8;

  static BoxDecoration card(ColorScheme scheme, {bool elevated = true}) {
    return BoxDecoration(
      color: scheme.surfaceContainerLow,
      borderRadius: BorderRadius.circular(AppRadius.lg),
      border: Border.all(
        color: scheme.outlineVariant.withValues(alpha: _borderAlpha),
      ),
      boxShadow: _shadows(scheme, elevated),
    );
  }

  static RoundedRectangleBorder tileShape(ColorScheme scheme) {
    return RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(AppRadius.lg),
      side: BorderSide(
        color: scheme.outlineVariant.withValues(alpha: _borderAlpha),
      ),
    );
  }

  static List<BoxShadow> _shadows(ColorScheme scheme, bool elevated) {
    if (!elevated || scheme.brightness == Brightness.dark) return const [];
    return [
      BoxShadow(
        color: scheme.shadow.withValues(alpha: _shadowAlpha),
        blurRadius: _blur,
        offset: const Offset(0, _shadowOffset),
      ),
    ];
  }
}
