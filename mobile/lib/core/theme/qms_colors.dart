import 'package:flutter/material.dart';

/// ألوان الحالة التي لا يغطيها [ColorScheme]: نجاح، تحذير، ولون التمييز الافتراضي.
class QmsColors extends ThemeExtension<QmsColors> {
  const QmsColors({
    required this.success,
    required this.onSuccess,
    required this.warning,
    required this.onWarning,
    required this.accent,
  });

  final Color success;
  final Color onSuccess;
  final Color warning;
  final Color onWarning;
  final Color accent;

  static QmsColors light(ColorScheme scheme) {
    return QmsColors(
      success: const Color(0xFF1B7F3A),
      onSuccess: Colors.white,
      warning: const Color(0xFF8A5A00),
      onWarning: Colors.white,
      accent: scheme.primary,
    );
  }

  static QmsColors dark(ColorScheme scheme) {
    return QmsColors(
      success: const Color(0xFF7DCEA0),
      onSuccess: const Color(0xFF06210F),
      warning: const Color(0xFFF0C674),
      onWarning: const Color(0xFF2A1C00),
      accent: scheme.primary,
    );
  }

  @override
  QmsColors copyWith({
    Color? success,
    Color? onSuccess,
    Color? warning,
    Color? onWarning,
    Color? accent,
  }) {
    return QmsColors(
      success: success ?? this.success,
      onSuccess: onSuccess ?? this.onSuccess,
      warning: warning ?? this.warning,
      onWarning: onWarning ?? this.onWarning,
      accent: accent ?? this.accent,
    );
  }

  @override
  QmsColors lerp(ThemeExtension<QmsColors>? other, double t) {
    if (other is! QmsColors) return this;
    return QmsColors(
      success: Color.lerp(success, other.success, t)!,
      onSuccess: Color.lerp(onSuccess, other.onSuccess, t)!,
      warning: Color.lerp(warning, other.warning, t)!,
      onWarning: Color.lerp(onWarning, other.onWarning, t)!,
      accent: Color.lerp(accent, other.accent, t)!,
    );
  }
}

extension QmsTheme on BuildContext {
  QmsColors get qmsColors => Theme.of(this).extension<QmsColors>()!;
}
