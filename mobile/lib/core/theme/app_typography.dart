import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

abstract final class AppTypography {
  static TextTheme textTheme(ColorScheme scheme) {
    final display = GoogleFonts.ibmPlexSansArabic;
    final body = GoogleFonts.ibmPlexSansArabic;
    final numerals = GoogleFonts.rubik;
    final onSurface = scheme.onSurface;
    final muted = scheme.onSurfaceVariant;
    const figures = [FontFeature.tabularFigures()];

    return TextTheme(
      displayLarge: numerals(
        fontSize: 96,
        fontWeight: FontWeight.w700,
        height: 1,
        color: scheme.secondary,
        letterSpacing: -2,
        fontFeatures: figures,
      ),
      displayMedium: numerals(
        fontSize: 64,
        fontWeight: FontWeight.w700,
        height: 1,
        color: scheme.secondary,
        fontFeatures: figures,
      ),
      displaySmall: display(
        fontSize: 28,
        fontWeight: FontWeight.w600,
        height: 1.2,
        color: onSurface,
      ),
      headlineLarge: display(
        fontSize: 24,
        fontWeight: FontWeight.w600,
        color: onSurface,
      ),
      headlineMedium: display(
        fontSize: 20,
        fontWeight: FontWeight.w500,
        color: onSurface,
      ),
      titleLarge: body(
        fontSize: 18,
        fontWeight: FontWeight.w600,
        color: onSurface,
        fontFeatures: figures,
      ),
      titleMedium: body(
        fontSize: 16,
        fontWeight: FontWeight.w600,
        color: onSurface,
      ),
      titleSmall: body(
        fontSize: 14,
        fontWeight: FontWeight.w600,
        color: onSurface,
      ),
      bodyLarge: body(
        fontSize: 16,
        fontWeight: FontWeight.w400,
        color: onSurface,
      ),
      bodyMedium: body(
        fontSize: 14,
        fontWeight: FontWeight.w400,
        color: onSurface,
      ),
      bodySmall: body(fontSize: 12, fontWeight: FontWeight.w400, color: muted),
      labelLarge: body(
        fontSize: 14,
        fontWeight: FontWeight.w500,
        letterSpacing: 0.2,
        color: onSurface,
      ),
      labelMedium: body(
        fontSize: 12,
        fontWeight: FontWeight.w500,
        color: muted,
      ),
      labelSmall: body(fontSize: 11, fontWeight: FontWeight.w500, color: muted),
    );
  }
}
